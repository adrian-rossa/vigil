"""Shared pytest fixtures for agent tests. Mock MCP clients avoid live cluster deps."""

import asyncio
from collections.abc import AsyncIterator
from unittest.mock import AsyncMock

import orchestrator.agent as orch_mod
import pytest
from diagnosis.context import DiagnosisContext
from orchestrator.locks import DeterministicLockManager
from orchestrator.models import FaultEvent


@pytest.fixture(autouse=True)
async def _isolated_run_registry(
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncIterator[None]:
    active: set[asyncio.Task] = set()
    monkeypatch.setattr(orch_mod, "_LOCK_MANAGER", DeterministicLockManager())
    monkeypatch.setattr(orch_mod, "_ACTIVE_RUNS", active)
    monkeypatch.setattr(orch_mod, "_DRAINING", asyncio.Event())
    monkeypatch.setattr(orch_mod, "_MERGED_REVISIONS", {})
    yield
    for task in active:
        task.cancel()
    await asyncio.gather(*active, return_exceptions=True)


@pytest.fixture
def sample_fault_event() -> FaultEvent:
    """K8s-1 wrong-image-tag Alertmanager payload."""
    return FaultEvent(
        receiver="vigil-webhook",
        status="firing",
        alerts=[
            {
                "status": "firing",
                "labels": {
                    "alertname": "KubePodImagePullBackOff",
                    "namespace": "default",
                    "deployment": "vigil-app",
                    "pod": "vigil-app-7d9f-xxxx",
                },
                "annotations": {
                    "summary": "Pod cannot pull image",
                    "description": "image vigil-app:bad-tag-v9 not found",
                },
                "startsAt": "2026-04-18T10:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
            }
        ],
        groupLabels={"alertname": "KubePodImagePullBackOff"},
        commonLabels={"namespace": "default", "deployment": "vigil-app"},
        commonAnnotations={"summary": "Pod cannot pull image"},
        externalURL="http://alertmanager.monitoring:9093",
        version="4",
        groupKey='{}:{alertname="KubePodImagePullBackOff"}',
    )


@pytest.fixture
def systemd_event() -> FaultEvent:
    return FaultEvent(
        receiver="vigil-webhook",
        status="firing",
        alerts=[
            {
                "status": "firing",
                "labels": {
                    "alertname": "NodeSystemdUnitFailed",
                    "node": "worker-1",
                    "systemd_unit": "k3s.service",
                },
                "annotations": {"summary": "unit down"},
                "startsAt": "2026-04-18T10:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
            }
        ],
        groupLabels={"alertname": "NodeSystemdUnitFailed"},
        commonLabels={"node": "worker-1"},
        commonAnnotations={"summary": "unit down"},
        externalURL="http://alertmanager.monitoring:9093",
        version="4",
        groupKey='{}:{alertname="NodeSystemdUnitFailed"}',
    )


@pytest.fixture
def mock_kubectl_mcp() -> AsyncMock:
    m = AsyncMock()
    m.call_tool = AsyncMock(
        return_value={"content": "pod/vigil-app-xxx ImagePullBackOff"}
    )
    return m


@pytest.fixture
def mock_flux_mcp() -> AsyncMock:
    m = AsyncMock()
    m.call_tool = AsyncMock(return_value={"content": "kustomization ok"})
    m.direct_call_tool = AsyncMock(
        side_effect=lambda tool, args: (
            {"content": '{"found": true, "ready": true, "revision": null}'}
            if tool == "get_kustomization_status"
            else {"content": "ok"}
        )
    )
    return m


@pytest.fixture
def mock_nixos_mcp() -> AsyncMock:
    m = AsyncMock()
    m.call_tool = AsyncMock(return_value={"content": "nixos rebuild ok"})
    return m


@pytest.fixture
def mock_git_mcp() -> AsyncMock:
    m = AsyncMock()
    m.call_tool = AsyncMock(return_value={"content": "ok"})
    m.direct_call_tool = AsyncMock(return_value={"content": "ok"})
    return m


@pytest.fixture
def mock_diagnosis_context() -> DiagnosisContext:
    return DiagnosisContext(
        source_branch="main",
        manifest_path="apps/vigil-app.yaml",
        live_yaml="live: yaml",
        declared_yaml="declared: yaml",
        diff="",
    )


@pytest.fixture(autouse=True)
def _default_build_diagnosis_context(monkeypatch: pytest.MonkeyPatch) -> None:
    import orchestrator.agent as orch_mod

    ctx = DiagnosisContext(
        source_branch="main",
        manifest_path="apps/vigil-app.yaml",
        live_yaml="live: yaml",
        declared_yaml="declared: yaml",
        diff="",
    )
    monkeypatch.setattr(
        orch_mod, "build_diagnosis_context", AsyncMock(return_value=ctx)
    )
