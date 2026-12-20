"""Deterministic alert filtering, signature normalization and incident registry"""

from __future__ import annotations

import os
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Literal

from .models import FaultEvent

IncidentPhase = Literal["diagnosing", "remediating", "verifying"]
IngressDecision = Literal["start", "attach", "defer", "suppress", "drop"]

# Prometheus/Alertmanager meta-alerts that never represent cluster faults
DEFAULT_IGNORED_ALERT_NAMES: frozenset[str] = frozenset(
    {
        "Watchdog",
        "InfoInhibitor",
    }
)

# Matches Kubernetes ReplicaSet + Pod random suffixes, e.g. "-7b9f8c6d5-xk2pq"
_POD_HASH_SUFFIX_BE = re.compile(r"-[a-z0-9]{5,10}-[a-z0-9]{5}$")

def load_ignored_alert_names(
    env_var: str = "VIGIL_IGNORED_ALERTS",
) -> frozenset[str]:
    """Combine universal ignored alerts"""
    raw = os.environ.get(env_var, "")
    extra = {item.strip() for item in raw.split(",") if item.strip()}
    return DEFAULT_IGNORED_ALERT_NAMES | extra


def normalize_pod_workload(pod_name: str) -> str:
    """Strip Deployment Pod suffixes to get workload name"""
    return _POD_HASH_SUFFIX_BE.sub("", pod_name.strip())


def _merged_labels(fault: FaultEvent) -> dict[str, str]:
    merged: dict[str, str] = {
        str(key): str(value) for key, value in fault.commonLabels.items() if value
    }
    if fault.alerts:
        first_labels = fault.alerts[0].get("labels") or {}
        if isinstance(first_labels, dict):
            for key, value in first_labels.items():
                if value:
                    merged[str(key)] = str(value)
    return merged


def alert_names_for_fault(fault: FaultEvent) -> frozenset[str]:
    """return the set of distinct alert names in the fault"""
    names: set[str] = set()
    for alert in fault.alerts:
        labels = alert.get("labels") or {}
        if isinstance(labels, dict) and labels.get("alertname"):
            names.add(str(labels["alertname"]))
    if not names:
        fallback = fault.groupLabels.get("alertname") or fault.commonLabels.get(
            "alertname"
        )
        if fallback:
            names.add(str(fallback))
    return frozenset(names)


def is_noise_fault(
    fault: FaultEvent,
    *,
    ignored_alerts: frozenset[str] = DEFAULT_IGNORED_ALERT_NAMES,
) -> str | None:
    """return a drop reason if fault is to be ignored else None"""
    if fault.status.lower() == "resolved":
        return "resolved_notification"

    names = alert_names_for_fault(fault)
    if names and names.issubset(ignored_alerts):
        return f"noise_alert:{','.join(sorted(names))}"
    return None

def merge_fault_events(
    primary: FaultEvent,
    extras: Sequence[FaultEvent]
) -> FaultEvent:
    """Merge alerts from extras into primary without duplicating"""
    if not extras:
        return primary
    combined = list(primary.alerts)
    seen = {
        (alert.get("fingerprint", ""), (alert.get("labels") or {}).get("alertname", ""))
        for alert in combined
    }
    for extra in extras:
        for alert in extra.alerts:
            key = (
                alert.get("fingerprint", ""),
                (alert.get("labels") or {}).get("alertname", ""),
            )
            if key not in seen:
                seen.add(key)
                combined.append(alert)
    return primary.model_copy(update={"alerts": combined})


def scope_key_for_fault(fault: FaultEvent) -> str:
    """Map FaultEvent to a canonical deduplication scope key"""
    labels = _merged_labels(fault)
    namespace = labels.get("namespace") or "default"

    for host_label in ("node", "host", "target_host"):
        if labels.get(host_label):
            return f"host:{labels[host_label].strip().lower()}"

    for workload_label in ("deployment", "statefulset", "daemonset"):
        if labels.get(workload_label):
            return f"workload:{namespace}/{labels[workload_label].strip()}"

    if labels.get("pod"):
        workload = normalize_pod_workload(labels["pod"])
        return f"workload:{namespace}/{workload}"

    if labels.get("service"):
        return f"service:{namespace}/{workload}"

    if labels.get("kustomization"):
        return f"kustomization:{namespace}/{labels['kustomization'].strip()}"

    if labels.get("namespace"):
        return f"namespace:{namespace}"

    alertname = labels.get("alertname") or "unknown"
    return f"alert:{alertname}"


@dataclass
class ActiveIncident:
    """Tracks in-flight incidents and attached/deferred alerts"""

    run_id: str
    scope_key: str
    phase: IncidentPhase
    started_at: float
    alertnames: set[str] = field(default_factory=set)
    attached_faults: list[FaultEvent] = field(default_factory=list)
    deferred_faults: list[FaultEvent] = field(default_factory=list)
    deferred_alertnames: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class IngressResult:
    """Routing outcome produced by ActiveIncidentRegistry.register()"""

    decision: IngressDecision
    scope_key: str
    reason: str
    incident_id: str | None = None


class ActiveIncidentRegistry:
    """Registry tracking active incidents, attachments and cooldowns"""

    def __init__(
        self,
        *,
        cooldown_s: float = 15.0,
        ignored_alerts: frozenset[str] | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._cooldown_s = cooldown_s
        self._ignored_alerts = (
            load_ignored_alert_names()
            if ignored_alerts is None
            else ignored_alerts
        )
        self._clock = clock
        self._active: dict[str, ActiveIncident] = {}
        self._cooldown_until: dict[tuple[str, str], float] = {}
        self.dropped_noise_count = 0
        self.attached_count = 0
        self.deferred_count = 0
        self.suppressed_count = 0

    def _prune_cooldowns(self, now: float) -> None:
        expired = [key for key, until in self._cooldown_until.items() if now >= until]
        for key in expired:
            del self._cooldown_until[key]

    def register(self, fault: FaultEvent, run_id: str) -> IngressResult:
        """Decide if to start, attach, defer, suppress or drop fault-alert"""
        noise_reason = is_noise_fault(fault, ignored_alerts=self._ignored_alerts)
        if noise_reason is not None:
            self.dropped_noise_count += 1
            return IngressResult(
                decision="drop",
                scope_key="",
                reason=noise_reason,
                incident_id=None,
            )
        
        scope_key = scope_key_for_fault(fault)
        names = alert_names_for_fault(fault)
        now = self._clock()
        self._prune_cooldowns(now)

        existing = self._active.get(scope_key)
        if existing is not None:
            if existing.phase == "diagnosing":
                if not names or names.issubset(existing.alertnames):
                    self.suppressed_count += 1
                    return IngressResult(
                        decision="suppress",
                        scope_key=scope_key,
                        reason="duplicate_during_diagnosis",
                        incident_id=existing.run_id,
                    )
                existing.attached_faults.append(fault)
                existing.alertnames.update(names)
                self.attached_count += 1
                return IngressResult(
                    decision="attach",
                    scope_key=scope_key,
                    reason="active_diagnosis",
                    incident_id=existing.run_id,
                )
            if names and not names.issubset(existing.alertnames):
                if not names.issubset(existing.deferred_alertnames):
                    existing.deferred_faults.append(fault)
                    existing.deferred_alertnames.update(names)
                self.deferred_count += 1
                return IngressResult(
                    decision="defer",
                    scope_key=scope_key,
                    reason=f"active_{existing.phase}_new_alert",
                    incident_id=existing.run_id,
                )
            self.suppressed_count += 1
            return IngressResult(
                decision="suppress",
                scope_key=scope_key,
                reason=f"active_{existing.phase}",
                incident_id=existing.run_id,
            )

        check_names = names or frozenset({""})
        if all((scope_key, name) in self._cooldown_until for name in check_names):
            self.deferred_count += 1
            return IngressResult(
                decision="defer",
                scope_key=scope_key,
                reason="post_remediation_cooldown",
                incident_id=None,
            )

        self._active[scope_key] = ActiveIncident(
            run_id=run_id,
            scope_key=scope_key,
            phase="diagnosing",
            started_at=now,
            alertnames=set(names),
        )
        return IngressResult(
            decision="start",
            scope_key=scope_key,
            reason="new_incident",
            incident_id=run_id,
        )
    
    def set_phase(
        self,
        scope_key: str,
        phase: IncidentPhase,
        *,
        run_id: str | None = None,
    ) -> None:
        """ Advance active incidents phase"""
        incident = self._active.get(scope_key)
        if incident is None:
            return
        if run_id is not None and incident.run_id != run_id:
            return
        incident.phase = phase
    
    def complete(
        self,
        scope_key: str,
        *,
        run_id: str | None = None,
        apply_cooldown: bool = True,
    ) -> tuple[FaultEvent, ...]:
        """Close active incident and start cooldown, return deferred faults"""
        incident = self._active.get(scope_key)
        if incident is None:
            return ()
        if run_id is not None and incident.run_id != run_id:
            return ()
        del self._active[scope_key]
        if apply_cooldown and self._cooldown_s > 0:
            until = self._clock() + self._cooldown_s
            cooled = incident.alertnames or {""}
            for name in cooled:
                self._cooldown_until[(scope_key, name)] = until
        return tuple(incident.deferred_faults)

    def cooldown_remaining_s(self, scope_key: str, fault: FaultEvent) -> float:
        """return seconds until faults clears cooldown on scope_key"""
        now = self._clock()
        self._prune_cooldowns(now)
        names = alert_names_for_fault(fault) or frozenset({""})
        waits = [
            self._cooldown_until[(scope_key, name)] - now
            for name in names
            if (scope_key, name) in self._cooldown_until
        ]
        return max(0.0, min(waits)) if len(waits) == len(names) else 0.0
    
    def get_attached_faults(self, scope_key: str) -> tuple[FaultEvent, ...]:
        """Return alerts attached to scope_key during diagnosis"""
        incident = self._active.get(scope_key)
        if incident is None:
            return ()
        return tuple(incident.attached_faults)

    def active_count(self) -> int:
        """Return number of active incidents"""
        return len(self._active)

    def active_scopes(self) -> frozenset[str]:
        """Return scope keys of all active incidents"""
        return frozenset(self._active)