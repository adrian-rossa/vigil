"""Watchdog: deterministic poll + absolute-health predicate tests.

Uses mocked kubectl-mcp / flux-mcp via AsyncMock so tests run without a live
cluster. Poll interval, window, and the healthy streak are monkey-patched to
sub-second / tiny values to keep the suite fast.
"""

from __future__ import annotations

import inspect
import json
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest
from watchdog import agent as watchdog_agent_mod
from watchdog.agent import (
    OS_CHECK_NODE_CONDITION,
    _coerce_rollout_status,
    _parse_pod_counts,
    capture_health_snapshot,
    is_workload_healthy,
    run_watchdog,
)
from watchdog.models import (
    HealthSnapshot,
    HealthSnapshotUnavailable,
    WatchdogDeps,
    WatchdogResult,
)


def _healthy_workload_snapshot(**overrides) -> HealthSnapshot:
    fields = {
        "workload_found": True,
        "generation": 4,
        "observed_generation": 4,
        "spec_replicas": 3,
        "ready_replicas": 3,
        "updated_replicas": 3,
        "available_replicas": 3,
        "available_condition": True,
        "progressing_ok": True,
        "progress_deadline_exceeded": False,
        "ready_pods": 3,
        "total_pods": 3,
        "flux_ready": True,
        "flux_revision": None,
        "captured_at": "2026-06-01T10:00:00Z",
    }
    fields.update(overrides)
    return HealthSnapshot(**fields)


def _rollout_json(**overrides) -> dict:
    status = {
        "kind": "Deployment",
        "namespace": "default",
        "name": "web",
        "found": True,
        "generation": 4,
        "observedGeneration": 4,
        "specReplicas": 3,
        "replicas": 3,
        "updatedReplicas": 3,
        "readyReplicas": 3,
        "availableReplicas": 3,
        "conditions": [
            {
                "type": "Available",
                "status": "True",
                "reason": "MinimumReplicasAvailable",
            },
            {
                "type": "Progressing",
                "status": "True",
                "reason": "NewReplicaSetAvailable",
            },
        ],
    }
    status.update(overrides)
    return status


def test_is_workload_healthy_true_for_converged_deployment() -> None:
    assert is_workload_healthy(_healthy_workload_snapshot(), None) is True


def test_is_workload_healthy_false_when_generation_not_observed() -> None:
    snap = _healthy_workload_snapshot(observed_generation=3)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_false_on_replica_inequality() -> None:
    snap = _healthy_workload_snapshot(ready_replicas=2)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_false_when_available_condition_false() -> None:
    snap = _healthy_workload_snapshot(available_condition=False)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_fast_fails_on_progress_deadline() -> None:
    snap = _healthy_workload_snapshot(progress_deadline_exceeded=True)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_statefulset_without_conditions() -> None:
    snap = _healthy_workload_snapshot(available_condition=None, progressing_ok=None)
    assert is_workload_healthy(snap, None) is True


def test_is_workload_healthy_false_when_workload_not_found() -> None:
    snap = _healthy_workload_snapshot(workload_found=False)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_false_on_revision_mismatch() -> None:
    snap = _healthy_workload_snapshot(
        flux_revision="chore/eval-cluster-baseline@sha1:deadbeefcafe"
    )
    assert is_workload_healthy(snap, "abc123") is False


def test_is_workload_healthy_true_on_revision_prefix_match() -> None:
    snap = _healthy_workload_snapshot(
        flux_revision="chore/eval-cluster-baseline@sha1:abc1234567890"
    )
    assert is_workload_healthy(snap, "abc123") is True


def test_is_workload_healthy_accepts_superseded_parallel_revision() -> None:
    snap = _healthy_workload_snapshot(
        flux_revision="chore/eval-cluster-baseline@sha1:222222222222"
    )
    assert (
        is_workload_healthy(
            snap,
            "111111111111",
            is_revision_applied=lambda applied, expected: (
                "2222222" in applied and expected.startswith("1111111")
            ),
        )
        is True
    )


def test_is_workload_healthy_false_when_flux_not_ready() -> None:
    snap = _healthy_workload_snapshot(flux_ready=False)
    assert is_workload_healthy(snap, None) is False


def test_is_workload_healthy_nonworkload_namespace_liveness() -> None:
    snap = HealthSnapshot(
        ready_pods=2,
        total_pods=2,
        flux_ready=True,
        captured_at="2026-06-01T10:00:00Z",
    )
    assert is_workload_healthy(snap, None) is True


def test_is_workload_healthy_nonworkload_fallback_unhealthy() -> None:
    snap = HealthSnapshot(
        ready_pods=1,
        total_pods=2,
        flux_ready=True,
        captured_at="2026-06-01T10:00:00Z",
    )
    assert is_workload_healthy(snap, None) is False


def test_parse_pod_counts_running_partial_not_ready() -> None:
    ready, total = _parse_pod_counts(
        {"content": "pod/a Running 0/1\npod/b Running 1/1"}
    )
    assert total == 2
    assert ready == 1


def test_parse_pod_counts_full_fraction_ready() -> None:
    ready, total = _parse_pod_counts(
        {"content": "pod/a Running 2/2\npod/b Running 2/2"}
    )
    assert total == 2
    assert ready == 2


def test_parse_pod_counts_raises_on_unrecognised_shape() -> None:
    with pytest.raises(HealthSnapshotUnavailable):
        _parse_pod_counts({"content": 42})


async def test_capture_health_snapshot_reads_rollout_for_workload() -> None:
    kubectl = AsyncMock()

    async def _call(name, args):
        if name == "rollout_status":
            return _rollout_json()
        return {"content": "pod/a Running 1/1\npod/b Running 1/1\npod/c Running 1/1"}

    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={
            "content": '{"found": true, "ready": true, "revision": "main@sha1:abc123"}'
        }
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
    )

    snap = await capture_health_snapshot(deps)

    assert snap.workload_found is True
    assert snap.observed_generation == 4
    assert snap.ready_replicas == 3
    assert snap.available_condition is True
    assert snap.progressing_ok is True
    assert snap.progress_deadline_exceeded is False
    assert snap.ready_pods == 3
    assert snap.flux_ready is True
    assert snap.flux_revision == "main@sha1:abc123"


def test_coerce_rollout_status_resolves_every_transport_shape() -> None:
    parsed = _rollout_json()
    assert _coerce_rollout_status(parsed) == parsed
    assert _coerce_rollout_status(json.dumps(parsed)) == parsed
    for key in ("content", "text", "result"):
        assert _coerce_rollout_status({key: json.dumps(parsed)}) == parsed


def test_coerce_rollout_status_indeterminate_on_unresolvable() -> None:
    for bad in ({"content": "Deployment: web\nDesired: 1"}, "not json", {"foo": "bar"}):
        with pytest.raises(HealthSnapshotUnavailable):
            _coerce_rollout_status(bad)


async def test_capture_health_snapshot_nonworkload_skips_rollout() -> None:
    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(return_value={"content": "pod/a Running 1/1"})
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(kubectl_mcp=kubectl, flux_mcp=flux, namespace="payments")

    snap = await capture_health_snapshot(deps)

    kubectl.direct_call_tool.assert_awaited_once_with(
        "get_pods", {"namespace": "payments"}
    )
    assert snap.workload_found is False
    assert snap.ready_pods == 1


async def test_capture_health_snapshot_flux_error_leaves_unknown() -> None:
    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(return_value={"content": "pod/a Running 1/1"})
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(side_effect=RuntimeError("mcp blip"))
    deps = WatchdogDeps(kubectl_mcp=kubectl, flux_mcp=flux)

    snap = await capture_health_snapshot(deps)

    assert snap.flux_ready is None
    assert snap.flux_revision is None


def test_watchdog_deps_defaults() -> None:
    deps = WatchdogDeps(kubectl_mcp=AsyncMock(), flux_mcp=AsyncMock())
    assert deps.namespace == "default"
    assert deps.flux_kustomization_name == "cluster-apps"
    assert deps.flux_kustomization_namespace == "flux-system"
    assert deps.target_kind is None


async def test_run_watchdog_healthy_after_streak(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 3)

    unhealthy = _rollout_json(readyReplicas=1, availableReplicas=1)
    healthy = _rollout_json()

    sequence = [unhealthy, healthy, healthy, healthy]
    calls = {"i": 0}

    async def _call(name, args):
        if name == "rollout_status":
            payload = sequence[min(calls["i"], len(sequence) - 1)]
            calls["i"] += 1
            return payload
        return {"content": "pod/a Running 1/1\npod/b Running 1/1\npod/c Running 1/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
    )

    result = await run_watchdog(deps)

    assert isinstance(result, WatchdogResult)
    assert result.degraded is False
    assert result.reason == "healthy"


async def test_run_watchdog_degraded_at_deadline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 3)

    kubectl = AsyncMock()

    async def _call(name, args):
        if name == "rollout_status":
            return _rollout_json(readyReplicas=0)
        return {"content": "pod/a Running 0/1"}

    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"
    assert result.snapshot is not None


async def test_run_watchdog_fast_fails_on_progress_deadline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 3)

    rollout = _rollout_json(
        conditions=[
            {
                "type": "Available",
                "status": "True",
                "reason": "MinimumReplicasAvailable",
            },
            {
                "type": "Progressing",
                "status": "False",
                "reason": "ProgressDeadlineExceeded",
            },
        ]
    )
    kubectl = AsyncMock()

    async def _call(name, args):
        if name == "rollout_status":
            return rollout
        return {"content": "pod/a Running 0/1"}

    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "progress_deadline_exceeded"


async def test_run_watchdog_skips_indeterminate_reads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 3)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(return_value={"content": 42})
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(kubectl_mcp=kubectl, flux_mcp=flux)

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


def test_watchdog_has_no_llm_dependency() -> None:
    """Watchdog is deterministic -- no build_model or pydantic_ai.Agent."""
    src = inspect.getsource(watchdog_agent_mod)
    assert "build_model" not in src
    assert "pydantic_ai.Agent" not in src


def test_watchdog_source_has_no_mutation_tool_names() -> None:
    """Watchdog OBSERVES. No suspend/patch/undo references in the module."""
    src = inspect.getsource(watchdog_agent_mod)
    for forbidden in ("apply_patch", "rollout_undo", "suspend_kustomization"):
        assert forbidden not in src, f"Watchdog must not reference {forbidden}"


def test_watchdog_deps_os_fields_default_to_none() -> None:
    deps = WatchdogDeps(kubectl_mcp=AsyncMock(), flux_mcp=AsyncMock())
    assert deps.nixos_mcp is None
    assert deps.target_host is None
    assert deps.os_check_kind is None
    assert deps.os_check_key is None
    assert deps.os_check_expected is None


async def test_run_watchdog_os_systemd_healthy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "Active: active (running) since Mon"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="systemd",
        os_check_key="nginx.service",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"


async def test_run_watchdog_os_systemd_inactive_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "Active: inactive (dead)"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="systemd",
        os_check_key="nginx.service",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_run_watchdog_os_without_a_check_degrades_and_reads_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)

    nixos = AsyncMock()
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"
    nixos.direct_call_tool.assert_not_called()


async def test_run_watchdog_os_sysctl_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "net.ipv4.ip_forward = 1"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="sysctl",
        os_check_key="net.ipv4.ip_forward",
        os_check_expected="1",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"


async def test_run_watchdog_os_sysctl_mismatch_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "net.ipv4.ip_forward = 0"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="sysctl",
        os_check_key="net.ipv4.ip_forward",
        os_check_expected="1",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_run_watchdog_os_probe_failure_degrades_without_propagating(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(side_effect=Exception("probe down"))
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="sysctl",
        os_check_key="net.ipv4.ip_forward",
        os_check_expected="1",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_run_watchdog_os_path_does_not_call_kubectl(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 1)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock()
    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "Active: active (running)"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="systemd",
        os_check_key="nginx.service",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    kubectl.direct_call_tool.assert_not_called()


_LEASE_BASE = datetime(2026, 11, 6, 10, 9, 38, 936388, tzinfo=timezone.utc)
_LEASE_STEP_S = 10
_LEASE_DURATION_S = 40


def _lease_at(step: int) -> str:
    return (_LEASE_BASE + timedelta(seconds=_LEASE_STEP_S * step)).strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ"
    )


def _describe_node(conditions: dict[str, str], renew: str | None = None) -> str:
    body = "".join(f"  {k}: {v}\n" for k, v in conditions.items())
    lease = (
        f"LeaseRenewTime: {renew}\nLeaseDurationSeconds: {_LEASE_DURATION_S}\n"
        if renew
        else "LeaseRenewTime: unavailable\n"
    )
    return f"Name: vigil-worker-2\nConditions:\n{body}KubeletVersion: v1.31\n{lease}"


def _describe_node_sequence(
    conditions: dict[str, str], renews: list[str | None], on_call=None
) -> AsyncMock:
    calls = 0

    async def _call(name, args):
        nonlocal calls
        index = min(calls, len(renews) - 1)
        calls += 1
        if on_call:
            on_call(calls)
        return {"content": _describe_node(conditions, renews[index])}

    return AsyncMock(side_effect=_call)


def _advancing_lease(conditions: dict[str, str]) -> AsyncMock:
    calls = 0

    async def _call(name, args):
        nonlocal calls
        calls += 1
        return {"content": _describe_node(conditions, _lease_at(calls))}

    return AsyncMock(side_effect=_call)


def _node_deps(kubectl: AsyncMock, **extra) -> WatchdogDeps:
    return WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=AsyncMock(),
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="Ready",
        os_check_expected="True",
        **extra,
    )


def _fast_watchdog(monkeypatch: pytest.MonkeyPatch, window: float, k: int) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", window)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", k)


async def test_node_condition_with_a_frozen_lease_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 0.2, 2)
    kubectl = AsyncMock()
    kubectl.direct_call_tool = _describe_node_sequence(
        {"Ready": "True"}, [_lease_at(0)]
    )

    result = await run_watchdog(_node_deps(kubectl))

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_node_condition_turns_healthy_after_the_lease_advances(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 5.0, 1)
    kubectl = AsyncMock()
    kubectl.direct_call_tool = _describe_node_sequence(
        {"Ready": "True"}, [_lease_at(0), _lease_at(0), _lease_at(1)]
    )

    result = await run_watchdog(_node_deps(kubectl))

    assert result.degraded is False
    assert kubectl.direct_call_tool.await_count == 3


async def test_node_condition_with_an_unavailable_lease_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 0.2, 1)
    kubectl = AsyncMock()
    kubectl.direct_call_tool = _describe_node_sequence({"Ready": "True"}, [None])

    result = await run_watchdog(_node_deps(kubectl))

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_stage_resets_the_lease_floor(monkeypatch: pytest.MonkeyPatch) -> None:
    _fast_watchdog(monkeypatch, 0.3, 2)
    staged: list[str] = []
    kubectl = AsyncMock()
    kubectl.direct_call_tool = _describe_node_sequence(
        {"Ready": "True"},
        [_lease_at(0), _lease_at(1), _lease_at(2), _lease_at(2)],
        on_call=lambda n: staged.append("vigil-worker-2") if n == 3 else None,
    )

    result = await run_watchdog(_node_deps(kubectl, staged_hosts=staged))

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_reading_during_a_stage_return_sets_no_lease_floor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 0.3, 1)
    staged: list[str] = []
    kubectl = AsyncMock()
    kubectl.direct_call_tool = _describe_node_sequence(
        {"Ready": "True"},
        [_lease_at(0), _lease_at(0), _lease_at(1)],
        on_call=lambda n: staged.append("vigil-worker-2") if n == 2 else None,
    )

    result = await run_watchdog(_node_deps(kubectl, staged_hosts=staged))

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_run_watchdog_os_node_disk_pressure_present_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(
        return_value={
            "content": _describe_node({"DiskPressure": "True", "Ready": "True"})
        }
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=AsyncMock(),
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="DiskPressure",
        os_check_expected="False",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"
    kubectl.direct_call_tool.assert_awaited_with(
        "describe_node", {"name": "vigil-worker-2"}
    )


async def test_run_watchdog_os_node_disk_pressure_cleared_healthy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = _advancing_lease(
        {"DiskPressure": "False", "Ready": "True"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=AsyncMock(),
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="DiskPressure",
        os_check_expected="False",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"


async def test_run_watchdog_os_node_not_ready_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.2)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(
        return_value={"content": _describe_node({"Ready": "False"})}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=AsyncMock(),
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="Ready",
        os_check_expected="True",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_run_watchdog_os_node_ready_healthy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = _advancing_lease({"Ready": "True"})
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=AsyncMock(),
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="Ready",
        os_check_expected="True",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"


async def test_run_watchdog_os_node_condition_does_not_call_nixos(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 1)

    kubectl = AsyncMock()
    kubectl.direct_call_tool = _advancing_lease(
        {"DiskPressure": "False", "Ready": "True"}
    )
    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock()
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="vigil-worker-2",
        os_check_kind=OS_CHECK_NODE_CONDITION,
        os_check_key="DiskPressure",
        os_check_expected="False",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    nixos.direct_call_tool.assert_not_called()


def _os_deps_with_stage_on_second_call(
    staged: list[str],
) -> tuple[WatchdogDeps, AsyncMock]:
    calls = 0

    async def _call(name, args):
        nonlocal calls
        calls += 1
        if calls == 2:
            staged.append("worker-1")
        return {"content": "Active: active (running) since Mon"}

    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(side_effect=_call)
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="systemd",
        os_check_key="nginx.service",
        staged_hosts=staged,
    )
    return deps, nixos.direct_call_tool


async def test_os_stage_during_a_probe_discards_that_reading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    streak_k = 3
    readings = streak_k + 2
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", streak_k)
    staged: list[str] = []
    deps, call_tool = _os_deps_with_stage_on_second_call(staged)

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.stages_seen == 1
    assert call_tool.await_count == readings


async def test_k8s_stage_during_a_probe_discards_that_reading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    streak_k = 3
    readings = streak_k + 2
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", streak_k)
    staged: list[str] = []
    calls = 0

    async def _snapshot(deps: WatchdogDeps) -> HealthSnapshot:
        nonlocal calls
        calls += 1
        if calls == 2:
            staged.append("worker-1")
        return _healthy_workload_snapshot()

    monkeypatch.setattr(watchdog_agent_mod, "capture_health_snapshot", _snapshot)
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(), flux_mcp=AsyncMock(), staged_hosts=staged
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.stages_seen == 1
    assert calls == readings


async def test_verdict_without_stages_reports_none_seen(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.01)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 5.0)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 2)
    nixos = AsyncMock()
    nixos.direct_call_tool = AsyncMock(
        return_value={"content": "Active: active (running) since Mon"}
    )
    deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        nixos_mcp=nixos,
        target_host="worker-1",
        os_check_kind="systemd",
        os_check_key="nginx.service",
    )

    result = await run_watchdog(deps)

    assert result.stages_seen == 0


async def test_consumer_workloads_ignores_unrelated_broken_pod(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 5.0, 2)

    async def _call(name, args):
        if name == "rollout_status":
            assert args == {"namespace": "default", "deployment": "vigil-app"}
            return _rollout_json(name="vigil-app", specReplicas=1, replicas=1,
                                 readyReplicas=1, updatedReplicas=1,
                                 availableReplicas=1)
        # Unrelated pod in the same namespace is broken (0/1).
        return {"content": "pod/vigil-app-1 Running 1/1\npod/other-app-1 Running 0/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="ConfigMap",
        target_name="vigil-app-nginx-config",
        consumer_workloads=("vigil-app",),
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"
    assert result.snapshot is not None
    assert result.snapshot.consumer_workloads_checked == 1
    assert result.snapshot.consumer_workloads_healthy == 1


async def test_consumer_workloads_unhealthy_consumer_degrades(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 0.15, 2)

    async def _call(name, args):
        if name == "rollout_status":
            return _rollout_json(name="vigil-app", specReplicas=1, readyReplicas=0,
                                 availableReplicas=0)
        return {"content": "pod/vigil-app-1 Running 0/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_call)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="ConfigMap",
        target_name="vigil-app-nginx-config",
        consumer_workloads=("vigil-app",),
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"


async def test_two_phase_waits_for_expected_revision_and_stamps_reconcile_ready(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 5.0, 2)
    revs = ["main@sha1:0000000", "main@sha1:abc1234", "main@sha1:abc1234"]
    flux_calls = {"i": 0}

    async def _kubectl(name, args):
        if name == "rollout_status":
            return _rollout_json()
        return {"content": "pod/a Running 1/1"}

    async def _flux(name, args):
        rev = revs[min(flux_calls["i"], len(revs) - 1)]
        flux_calls["i"] += 1
        return {"content": json.dumps({"found": True, "ready": True, "revision": rev})}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_kubectl)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(side_effect=_flux)
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
        expected_revision="abc1234",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"
    assert result.reconcile_ready_at is not None


async def test_two_phase_reconcile_timeout_returns_reconcile_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 0.08, 2)

    async def _kubectl(name, args):
        if name == "rollout_status":
            return _rollout_json()
        return {"content": "pod/a Running 1/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_kubectl)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={
            "content": '{"found": true, "ready": true, "revision": "main@sha1:old000"}'
        }
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
        expected_revision="new999",
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "reconcile_timeout"
    assert result.reconcile_ready_at is None


async def test_stale_progress_deadline_before_observed_gen_does_not_fast_fail(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fast_watchdog(monkeypatch, 5.0, 2)
    stale = _rollout_json(
        generation=5,
        observedGeneration=4,
        conditions=[
            {"type": "Available", "status": "True", "reason": "MinReady"},
            {
                "type": "Progressing",
                "status": "False",
                "reason": "ProgressDeadlineExceeded",
            },
        ],
    )
    fresh = _rollout_json(generation=5, observedGeneration=5)
    seq = [stale, fresh, fresh]
    idx = {"i": 0}

    async def _kubectl(name, args):
        if name == "rollout_status":
            item = seq[min(idx["i"], len(seq) - 1)]
            idx["i"] += 1
            return item
        return {"content": "pod/a Running 1/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_kubectl)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={
            "content": '{"found": true, "ready": true, "revision": "main@sha1:abc1234"}'
        }
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="web",
        expected_revision="abc1234",
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"


def test_adaptive_convergence_windows_by_target_kind() -> None:
    base = WatchdogDeps(kubectl_mcp=AsyncMock(), flux_mcp=AsyncMock())
    os_deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(), flux_mcp=AsyncMock(), target_host="vigil-worker-1"
    )
    cm_deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        target_kind="ConfigMap",
        target_name="vigil-app-nginx-config",
    )
    dep_deps = WatchdogDeps(
        kubectl_mcp=AsyncMock(),
        flux_mcp=AsyncMock(),
        target_kind="Deployment",
        target_name="vigil-app",
    )

    assert watchdog_agent_mod._convergence_window_s(os_deps) == 120.0
    assert watchdog_agent_mod._convergence_window_s(cm_deps) == 420.0
    assert watchdog_agent_mod._convergence_window_s(dep_deps) == 180.0
    assert watchdog_agent_mod._convergence_window_s(base) == 300.0


async def test_host_repair_deferral_prevents_false_rollback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.05)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.12)
    monkeypatch.setattr(watchdog_agent_mod, "HOST_DEFER_MAX_S", 0.6)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 1)

    state = {"polls": 0, "host_locked": True}

    async def _kubectl(name, args):
        if name == "rollout_status":
            state["polls"] += 1
            if state["polls"] >= 4:
                state["host_locked"] = False
                return _rollout_json()
            return _rollout_json(readyReplicas=0, availableReplicas=0)
        return {"content": "pod/a Running 1/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_kubectl)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="internal-worker",
        target_hosts=("vigil-worker-1",),
        is_host_repair_active=lambda host: (
            host == "vigil-worker-1" and state["host_locked"]
        ),
    )

    result = await run_watchdog(deps)

    assert result.degraded is False
    assert result.reason == "healthy"
    assert state["polls"] >= 4


async def test_host_repair_deferral_respects_max_cap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(watchdog_agent_mod, "POLL_INTERVAL_S", 0.02)
    monkeypatch.setattr(watchdog_agent_mod, "WINDOW_S", 0.06)
    monkeypatch.setattr(watchdog_agent_mod, "HOST_DEFER_MAX_S", 0.08)
    monkeypatch.setattr(watchdog_agent_mod, "HEALTHY_STREAK_K", 1)

    async def _kubectl(name, args):
        if name == "rollout_status":
            return _rollout_json(readyReplicas=0, availableReplicas=0)
        return {"content": "pod/a Running 0/1"}

    kubectl = AsyncMock()
    kubectl.direct_call_tool = AsyncMock(side_effect=_kubectl)
    flux = AsyncMock()
    flux.direct_call_tool = AsyncMock(
        return_value={"content": '{"found": true, "ready": true}'}
    )
    deps = WatchdogDeps(
        kubectl_mcp=kubectl,
        flux_mcp=flux,
        target_kind="Deployment",
        target_name="internal-worker",
        target_hosts=("vigil-worker-1",),
        is_host_repair_active=lambda _host: True,
    )

    result = await run_watchdog(deps)

    assert result.degraded is True
    assert result.reason == "deadline_reached"