"""Unit tests for ActiveIncidentRegistry and alert normalization."""

from __future__ import annotations

import pytest
from orchestrator.models import FaultEvent
from orchestrator.registry import (
    ActiveIncidentRegistry,
    is_noise_fault,
    load_ignored_alert_names,
    normalize_pod_workload,
    scope_key_for_fault,
)


def _fault(
    labels: dict[str, str],
    *,
    status: str = "firing",
    common_labels: dict[str, str] | None = None,
) -> FaultEvent:
    return FaultEvent(
        receiver="vigil-webhook",
        status=status,
        alerts=[
            {
                "status": status,
                "labels": labels,
                "annotations": {},
                "startsAt": "2026-12-19T00:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
            }
        ],
        groupLabels={"alertname": labels.get("alertname", "TestAlert")},
        commonLabels=common_labels or {},
        commonAnnotations={},
        externalURL="http://alertmanager:9093",
        version="4",
        groupKey="{}:{}",
    )


def test_pod_and_deployment_alerts_normalize_to_same_scope_key() -> None:
    assert normalize_pod_workload("vigil-app-7b9f8c6d5-xk2pq") == "vigil-app"
    assert normalize_pod_workload("kube-state-metrics") == "kube-state-metrics"

    pod_fault = _fault(
        {
            "alertname": "KubePodCrashLooping",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-xk2pq",
        }
    )
    dep_fault = _fault(
        {
            "alertname": "KubeDeploymentReplicasMismatch",
            "namespace": "default",
            "deployment": "vigil-app",
        }
    )
    assert scope_key_for_fault(pod_fault) == "workload:default/vigil-app"
    assert scope_key_for_fault(dep_fault) == "workload:default/vigil-app"


def test_default_ignores_only_meta_alerts_and_loads_env_silences(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("VIGIL_IGNORED_ALERTS", raising=False)
    reg_default = ActiveIncidentRegistry()

    # Universal meta-alerts + resolved notifications are dropped by default.
    assert reg_default.register(
        _fault({"alertname": "Watchdog"}), "r1"
    ).decision == "drop"
    assert (
        reg_default.register(_fault({"alertname": "InfoInhibitor"}), "r2").decision
        == "drop"
    )
    assert (
        reg_default.register(
            _fault({"alertname": "KubePodNotReady", "pod": "a"}, status="resolved"),
            "r3",
        ).decision
        == "drop"
    )
    # Cluster-specific alerts are NOT hardcoded as ignored by default.
    assert (
        reg_default.register(
            _fault({"alertname": "KubeSchedulerDown"}), "r4"
        ).decision
        == "start"
    )

    # Operator env var enables k3s scrape silences without hardcoding.
    monkeypatch.setenv(
        "VIGIL_IGNORED_ALERTS",
        "KubeSchedulerDown, KubeControllerManagerDown, KubeProxyDown",
    )
    assert "KubeSchedulerDown" in load_ignored_alert_names()
    reg_k3s = ActiveIncidentRegistry()
    assert (
        reg_k3s.register(_fault({"alertname": "KubeSchedulerDown"}), "r5").decision
        == "drop"
    )


def test_same_workload_attaches_suppresses_and_defers_by_phase() -> None:
    reg = ActiveIncidentRegistry(ignored_alerts=frozenset())

    oom = _fault(
        {
            "alertname": "KubeContainerOOMKilled",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-aaa11",
        }
    )
    oom_repeat = _fault(
        {
            "alertname": "KubeContainerOOMKilled",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-bbb22",
        }
    )
    late_fault_b = _fault(
        {
            "alertname": "KubePodNotReady",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-ccc33",
        }
    )
    crashloop = _fault(
        {
            "alertname": "KubePodCrashLooping",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-ddd44",
        }
    )

    start = reg.register(oom, "run-1")
    assert start.decision == "start"

    # Duplicate alert during diagnosis suppressed.
    dup = reg.register(oom_repeat, "run-2")
    assert dup.decision == "suppress"
    assert dup.reason == "duplicate_during_diagnosis"

    # Unseen alertname during diagnosis attaches to run-1.
    attach = reg.register(crashloop, "run-2b")
    assert attach.decision == "attach"
    assert attach.reason == "active_diagnosis"

    # Drain atomically hands attached alerts to run-1 and moves phase to analyzing.
    drained = reg.drain_attached_and_freeze(start.scope_key, run_id="run-1")
    assert len(drained) == 1
    assert drained[0].alerts[0]["labels"]["alertname"] == "KubePodCrashLooping"

    # Once remediating: duplicate alertname is suppressed, unseen alertname is deferred.
    reg.set_phase(start.scope_key, "remediating", run_id="run-1")
    suppressed = reg.register(oom_repeat, "run-3")
    assert suppressed.decision == "suppress"
    assert suppressed.reason == "active_remediating"

    deferred = reg.register(late_fault_b, "run-4")
    assert deferred.decision == "defer"
    assert deferred.reason == "active_remediating_new_alert"
    assert reg.deferred_count == 1

    # Complete run-1: returns deferred Fault B and leaves no cooldown blocking retries.
    returned_deferred = reg.complete(start.scope_key, run_id="run-1")
    assert len(returned_deferred) == 1
    assert returned_deferred[0].alerts[0]["labels"]["alertname"] == "KubePodNotReady"

    started_b = reg.register(late_fault_b, "run-5")
    assert started_b.decision == "start"
    assert started_b.incident_id == "run-5"
    reg.complete(started_b.scope_key, run_id="run-5")

    assert reg.register(oom, "run-6").decision == "start"


def test_mid_diagnosis_freeze_defers_new_alert_until_complete() -> None:
    reg = ActiveIncidentRegistry(ignored_alerts=frozenset())

    oom = _fault(
        {
            "alertname": "KubeContainerOOMKilled",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-aaa11",
        }
    )
    crashloop = _fault(
        {
            "alertname": "KubePodCrashLooping",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-bbb22",
        }
    )
    pod_not_ready = _fault(
        {
            "alertname": "KubePodNotReady",
            "namespace": "default",
            "pod": "vigil-app-7b9f8c6d5-ccc33",
        }
    )

    start = reg.register(oom, "run-1")
    assert start.decision == "start"

    # Before drain_attached_and_freeze: unseen alert attaches.
    attached = reg.register(crashloop, "run-2")
    assert attached.decision == "attach"
    assert attached.reason == "active_diagnosis"

    # Freezing drains attached alerts and moves phase to "analyzing".
    drained = reg.drain_attached_and_freeze(start.scope_key, run_id="run-1")
    assert len(drained) == 1
    assert drained[0].alerts[0]["labels"]["alertname"] == "KubePodCrashLooping"

    # After freeze (while LLM is running): unseen alert defers instead of dropping.
    deferred = reg.register(pod_not_ready, "run-3")
    assert deferred.decision == "defer"
    assert deferred.reason == "active_analyzing_new_alert"

    # Deferred alert is returned when run-1 completes.
    followups = reg.complete(start.scope_key, run_id="run-1")
    assert len(followups) == 1
    assert followups[0].alerts[0]["labels"]["alertname"] == "KubePodNotReady"


def test_independent_faults_start_concurrently() -> None:
    reg = ActiveIncidentRegistry(ignored_alerts=frozenset())
    f_app = _fault(
        {
            "alertname": "KubePodNotReady",
            "namespace": "default",
            "deployment": "vigil-app",
        }
    )
    f_worker = _fault(
        {
            "alertname": "KubePodNotReady",
            "namespace": "monitoring",
            "deployment": "internal-worker",
        }
    )
    f_host = _fault({"alertname": "NodeNotReady", "node": "vigil-worker-1"})

    assert reg.register(f_app, "run-a").decision == "start"
    assert reg.register(f_worker, "run-b").decision == "start"
    assert reg.register(f_host, "run-c").decision == "start"
    assert reg.active_count() == 3


def test_label_scoped_ignored_alert_rule() -> None:
    ignored = frozenset({"TargetDown:job=node-exporter"})
    ne_fault = _fault(
        {"alertname": "TargetDown", "job": "node-exporter", "severity": "warning"}
    )
    app_fault = _fault(
        {"alertname": "TargetDown", "job": "vigil-app", "severity": "warning"}
    )
    assert is_noise_fault(ne_fault, ignored_alerts=ignored) == "noise_alert:TargetDown"
    assert is_noise_fault(app_fault, ignored_alerts=ignored) is None