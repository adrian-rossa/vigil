from __future__ import annotations

import asyncio
import logging
import os
import time
from datetime import datetime, timezone

import httpx

from .agent import active_run_count, run_orchestration, track_run, build_run_id
from .models import FaultEvent
from .registry import ActiveIncidentRegistry

log = logging.getLogger("vigil.orchestrator.poller")

_DEFAULT_PROM_URL = "http://10.250.0.10:9090"

_AUTH_FAILURE_STATUSES = frozenset({401, 403})


def _init_poller_health(app) -> dict:
    health = {"consecutive_failures": 0, "last_success_at": None}
    app.state.poller_health = health
    return health


def _is_auth_failure(exc: Exception) -> bool:
    return (
        isinstance(exc, httpx.HTTPStatusError)
        and exc.response.status_code in _AUTH_FAILURE_STATUSES
    )


def _state_get(app: object, attr: str) -> object | None:
    """Safely read an explicitly set attribute on FastAPI State or test stubs."""
    state = getattr(app, "state", None)
    if state is None:
        return None
    backing = getattr(state, "_state", None)
    if isinstance(backing, dict):
        return backing.get(attr)
    return vars(state).get(attr)


def _alert_to_fault_event(alert: dict) -> FaultEvent:
    labels = alert.get("labels", {})
    annotations = alert.get("annotations", {})
    prom_url = os.environ.get("PROMETHEUS_URL", _DEFAULT_PROM_URL)
    return FaultEvent(
        receiver="prometheus-poller",
        status="firing",
        alerts=[
            {
                "status": "firing",
                "labels": labels,
                "annotations": annotations,
                "startsAt": alert.get("activeAt", ""),
                "endsAt": "",
                "generatorURL": "",
                "fingerprint": alert.get("fingerprint", ""),
            }
        ],
        groupLabels={"alertname": labels.get("alertname", "unknown")},
        commonLabels=labels,
        commonAnnotations=annotations,
        externalURL=prom_url,
        version="4",
        groupKey=f"poller/{labels.get('alertname', 'unknown')}",
        truncatedAlerts=0,
    )


async def prometheus_poller(app) -> None:
    enabled = os.environ.get("PROM_POLLER_ENABLED", "true").lower() == "true"
    if not enabled:
        log.info("poller: disabled (PROM_POLLER_ENABLED=false)")
        return

    poll_interval = int(os.environ.get("PROM_POLL_INTERVAL_S", "120"))
    prom_url = os.environ.get("PROMETHEUS_URL", _DEFAULT_PROM_URL)
    handled_ttl = int(os.environ.get("PROM_HANDLED_TTL_S", "600"))
    model_name = os.environ.get("LLM_MODEL_NAME", "unknown")
    handled: dict[str, float] = {}
    existing_reg = _state_get(app, "registry")
    registry = (
        existing_reg
        if isinstance(existing_reg, ActiveIncidentRegistry)
        else ActiveIncidentRegistry()
    )
    health = _init_poller_health(app)

    async with httpx.AsyncClient() as client:
        while True:
            await asyncio.sleep(poll_interval)
            now = time.monotonic()
            handled = {k: v for k, v in handled.items() if v > now}

            try:
                r = await client.get(f"{prom_url}/api/v1/alerts", timeout=10)
                r.raise_for_status()
                alerts = r.json().get("data", {}).get("alerts", [])
            except Exception as exc:
                health["consecutive_failures"] += 1
                if _is_auth_failure(exc):
                    log.error("poller: prometheus query rejected (auth): %s", exc)
                else:
                    log.warning("poller: prometheus query failed: %s", exc)
                continue

            health["consecutive_failures"] = 0
            health["last_success_at"] = datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )

            for alert in alerts:
                if alert.get("state") != "firing":
                    continue
                fp = alert.get("fingerprint") or str(alert.get("labels", {}))
                if fp in handled:
                    continue
                event = _alert_to_fault_event(alert)
                run_id, _, _ = build_run_id("autonomous", model_name, seed=None)
                ingress = registry.register(event, run_id)
                if ingress.decision == "defer":
                    log.info(
                        "poller: deffered alert %s scope=%s reason=%s",
                        alert.get("labels", {}).get("alertname", "unknown"),
                        ingress.scope_key,
                        ingress.reason,
                    )
                    continue
                handled[fp] = now + handled_ttl
                if ingress.decision != "start":
                    log.info(
                        "poller: %s alert %s scope=%s reason=%s",
                        ingress.decision,
                        alert.get("labels", {}).get("alertname", "unknown"),
                        ingress.scope_key,
                        ingress.reason,
                    )
                    continue
                log.info(
                    "poller: detected firing alert %s fingerprint=%s",
                    alert.get("labels", {}).get("alertname", "unknown"),
                    fp,
                )
                raw_factory = _state_get(app, "git_mcp_factory")
                task = asyncio.create_task(
                    run_orchestration(
                        event,
                        kubectl_mcp=app.state.kubectl_mcp,
                        flux_mcp=app.state.flux_mcp,
                        nixos_mcp=app.state.nixos_mcp,
                        git_mcp=app.state.git_mcp,
                        scenario="autonomous",
                        seed=None,
                        model_name=model_name,
                        run_id=run_id,
                        git_mcp_factory=raw_factory if callable(raw_factory) else None,
                        registry=registry,
                        scope_key=ingress.scope_key,
                    )
                )
                track_run(task)
