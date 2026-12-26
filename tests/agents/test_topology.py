"""Unit tests for cross-layer cluster topology collection and formatting."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock

from diagnosis.models import DiagnosisDeps
from diagnosis.topology import (
    build_cluster_topology,
    format_topology_summary,
    normalize_sysctl_value,
    parse_declared_sysctls,
    parse_pod_node_edges,
    parse_service_target_edges,
)


def _make_deps(
    *,
    kubectl_side_effect=None,
    git_side_effect=None,
    nixos_side_effect=None,
) -> DiagnosisDeps:
    mock_kubectl = AsyncMock()
    mock_kubectl.direct_call_tool = AsyncMock(side_effect=kubectl_side_effect)
    mock_git = AsyncMock()
    mock_git.direct_call_tool = AsyncMock(side_effect=git_side_effect)
    mock_nixos = AsyncMock()
    mock_nixos.direct_call_tool = AsyncMock(side_effect=nixos_side_effect)
    return DiagnosisDeps(
        run_id="test-topology",
        kubectl_mcp=mock_kubectl,
        nixos_mcp=mock_nixos,
        git_mcp=mock_git,
        flux_mcp=AsyncMock(),
    )


def test_normalize_and_parse_declared_sysctls_preserves_multi_token_and_tabs() -> None:
    nix = """
    { lib, ... }:
    {
      boot.kernel.sysctl = {
        "net.bridge.bridge-nf-call-iptables" = 1;
        "net.ipv4.ip_local_port_range" = lib.mkForce "32768 60999";
      };
      boot.kernel.sysctl."net.ipv4.ip_forward" = lib.mkDefault 1;
    }
    """
    declared = parse_declared_sysctls(nix)
    assert declared == {
        "net.bridge.bridge-nf-call-iptables": "1",
        "net.ipv4.ip_local_port_range": "32768 60999",
        "net.ipv4.ip_forward": "1",
    }
    assert (
        normalize_sysctl_value("net.ipv4.ip_local_port_range = 32768\t60999")
        == declared["net.ipv4.ip_local_port_range"]
    )


def test_parse_pod_node_edges_extracts_node_owner_and_waiting_reason() -> None:
    pod_list_yaml = """
    apiVersion: v1
    kind: List
    items:
      - apiVersion: v1
        kind: Pod
        metadata:
          name: vigil-app-7b9f-abc12
          namespace: default
          ownerReferences:
            - kind: ReplicaSet
              name: vigil-app-7b9f
        spec:
          nodeName: vigil-worker-1
        status:
          phase: Running
          containerStatuses:
            - name: app
              ready: false
              state:
                waiting:
                  reason: CrashLoopBackOff
    """
    edges = parse_pod_node_edges(pod_list_yaml, "default")
    assert len(edges) == 1
    edge = edges[0]
    assert edge.pod_name == "vigil-app-7b9f-abc12"
    assert edge.node_name == "vigil-worker-1"
    assert edge.owner_kind == "ReplicaSet"
    assert edge.owner_name == "vigil-app-7b9f"
    assert edge.ready is False
    assert edge.waiting_reason == "CrashLoopBackOff"


def test_parse_service_target_edges_counts_ready_and_not_ready_endpoints() -> None:
    svc_yaml = """
    apiVersion: v1
    kind: List
    items:
      - apiVersion: v1
        kind: Service
        metadata:
          name: app-backend
          namespace: default
        spec:
          selector:
            app: vigil-app
          ports:
            - port: 80
              targetPort: 8080
    """
    ep_yaml = """
    apiVersion: v1
    kind: List
    items:
      - apiVersion: v1
        kind: Endpoints
        metadata:
          name: app-backend
          namespace: default
        subsets:
          - notReadyAddresses:
              - ip: 10.42.1.5
    """
    edges = parse_service_target_edges(svc_yaml, ep_yaml, "default")
    assert len(edges) == 1
    assert edges[0].service_name == "app-backend"
    assert edges[0].ports == ("80->8080",)
    assert edges[0].selector == {"app": "vigil-app"}
    assert edges[0].ready_endpoints == 0
    assert edges[0].not_ready_endpoints == 1


async def test_build_cluster_topology_detects_worker_role_sysctl_drift() -> None:
    inventory = json.dumps(
        {"hosts": [{"name": "vigil-worker-1", "role": "worker"}]}
    )
    agent_nix = """
    {
      boot.kernel.sysctl = {
        "net.ipv4.ip_local_port_range" = "32768 60999";
      };
    }
    """

    pods_table = (
        "NAMESPACE        NAME        STATUS        READY\n"
        "default        vigil-app-abc        Running        1/2\n"
    )
    describe_text = (
        "Name:      vigil-app-abc\n"
        "Namespace: default\n"
        "Node:      vigil-worker-1\n"
        "Status:    Running\n"
        "ContainerStatuses:\n"
        "  vigil-app: Ready=false RestartCount=2\n"
        "Events:\n"
        "  5s  Warning  Unhealthy  Readiness probe failed\n"
    )

    async def kubectl_side_effect(tool, args):
        if tool == "get_pods":
            return pods_table
        if tool == "describe_pod":
            return describe_text
        return "apiVersion: v1\nkind: List\nitems: []"

    async def git_side_effect(tool, args):
        if tool == "read_file" and args["path"] == "infra/inventory.json":
            return json.dumps(
                {"branch": "main", "path": args["path"], "content": inventory}
            )
        if tool == "read_file" and args["path"] == "infra/nixos/modules/k3s/agent.nix":
            return json.dumps(
                {"branch": "main", "path": args["path"], "content": agent_nix}
            )
        return json.dumps({"branch": "main", "path": args["path"], "content": "{ }"})

    async def nixos_side_effect(tool, args):
        if tool == "get_sysctl" and args["key"] == "net.ipv4.ip_local_port_range":
            return {"content": "net.ipv4.ip_local_port_range = 32000\t32003"}
        return {"content": ""}

    deps = _make_deps(
        kubectl_side_effect=kubectl_side_effect,
        git_side_effect=git_side_effect,
        nixos_side_effect=nixos_side_effect,
    )
    snap = await build_cluster_topology(deps, "default")

    assert snap.nodes == ("vigil-worker-1",)
    assert len(snap.sysctl_drifts) == 1
    drift = snap.sysctl_drifts[0]
    assert drift.host == "vigil-worker-1"
    assert drift.key == "net.ipv4.ip_local_port_range"
    assert drift.live == "32000 32003"
    assert drift.declared == "32768 60999"
    assert drift.source_file == "infra/nixos/modules/k3s/agent.nix"

    summary = format_topology_summary(snap)
    assert "DRIFT vigil-worker-1 net.ipv4.ip_local_port_range" in summary


async def test_build_cluster_topology_no_drift_when_live_matches_with_tab() -> None:
    inventory = json.dumps(
        {"hosts": [{"name": "vigil-worker-1", "role": "worker"}]}
    )
    agent_nix = """
    {
      boot.kernel.sysctl = {
        "net.ipv4.ip_local_port_range" = "32768 60999";
      };
    }
    """

    async def kubectl_side_effect(tool, args):
        return {"content": "apiVersion: v1\nkind: List\nitems: []"}

    async def git_side_effect(tool, args):
        if args["path"] == "infra/inventory.json":
            return {"content": inventory}
        if args["path"] == "infra/nixos/modules/k3s/agent.nix":
            return {"content": agent_nix}
        return {"content": "{ }"}

    async def nixos_side_effect(tool, args):
        return {"content": "net.ipv4.ip_local_port_range = 32768\t60999"}

    deps = _make_deps(
        kubectl_side_effect=kubectl_side_effect,
        git_side_effect=git_side_effect,
        nixos_side_effect=nixos_side_effect,
    )
    snap = await build_cluster_topology(
        deps, "default", extra_hosts=("vigil-worker-1",)
    )

    assert snap.sysctl_drifts == ()
    assert "none detected" in format_topology_summary(snap)


async def test_build_cluster_topology_degrades_gracefully_and_respects_cap() -> None:
    async def kubectl_side_effect(tool, args):
        if args["kind"] == "Endpoints":
            raise RuntimeError("endpoints unreachable")
        return {"content": "apiVersion: v1\nkind: List\nitems: []"}

    async def git_side_effect(tool, args):
        if args["path"] == "infra/inventory.json":
            return {
                "content": json.dumps(
                    {"hosts": [{"name": "vigil-worker-1", "role": "worker"}]}
                )
            }
        if args["path"] == "infra/nixos/modules/k3s/agent.nix":
            return {
                "content": 'boot.kernel.sysctl = { "net.ipv4.ip_forward" = 1; };'
            }
        return {"content": "{ }"}

    async def nixos_side_effect(tool, args):
        raise TimeoutError("ssh timed out")

    deps = _make_deps(
        kubectl_side_effect=kubectl_side_effect,
        git_side_effect=git_side_effect,
        nixos_side_effect=nixos_side_effect,
    )
    snap = await build_cluster_topology(
        deps, "default", extra_hosts=("vigil-worker-1",)
    )

    assert snap.sysctl_drifts == ()
    assert len(snap.warnings) >= 2
    capped = format_topology_summary(snap, max_chars=120)
    assert len(capped) <= 120
    assert capped.endswith("...(truncated)")


async def test_declared_sysctl_value_preserves_multi_token_range() -> None:
    from diagnosis.context import declared_sysctl_value

    nix = 'boot.kernel.sysctl = { "net.ipv4.ip_local_port_range" = "32768 60999"; };'
    assert declared_sysctl_value(nix, "net.ipv4.ip_local_port_range") == "32768 60999"


def test_sysctl_recovery_expected_falls_back_to_topology_for_k8s_alert() -> None:
    from diagnosis.context import DiagnosisContext
    from diagnosis.models import DiagnosisReport
    from diagnosis.topology import ClusterTopologySnapshot, SysctlDriftItem
    from orchestrator.agent import _sysctl_recovery_expected

    drift = SysctlDriftItem(
        host="vigil-worker-1",
        key="net.ipv4.ip_local_port_range",
        declared="32768 60999",
        live="32000 32003",
        source_file="infra/nixos/modules/k3s/agent.nix",
    )
    snap = ClusterTopologySnapshot(
        namespace="default",
        pods=(),
        services=(),
        nodes=("vigil-worker-1",),
        sysctl_drifts=(drift,),
    )
    ctx = DiagnosisContext(
        source_branch="main",
        manifest_path="apps/vigil-app.yaml",
        live_yaml="kind: Deployment\n",
        declared_yaml="kind: Deployment\n",
        diff="",
        topology=snap,
    )
    report = DiagnosisReport(
        root_cause="ephemeral port range narrowed on vigil-worker-1",
        root_cause_component="vigil-worker-1",
        severity="high",
        affected_resources=["Deployment/vigil-app (default)", "Node/vigil-worker-1"],
        evidence="DRIFT vigil-worker-1 net.ipv4.ip_local_port_range",
        drift_classification="live_only_drift",
        recommended_action="nixos_rebuild",
        discovered_sysctl_key="net.ipv4.ip_local_port_range",
        confidence=0.9,
    )
    assert _sysctl_recovery_expected(report, ctx) == "32768 60999"


def test_watchdog_parse_sysctl_normalizes_tabs() -> None:
    from watchdog.agent import _parse_sysctl_value

    assert (
        _parse_sysctl_value("net.ipv4.ip_local_port_range = 32768\t60999\n")
        == "32768 60999"
    )


async def test_truncated_service_list_and_get_nodes_fallback() -> None:
    truncated_svcs = (
        "apiVersion: v1\nitems:\n"
        "- apiVersion: v1\n  kind: Service\n"
        "  metadata:\n    name: app-backend\n    namespace: default\n"
        "  spec:\n    selector:\n      app: app-backend\n"
        "    ports:\n    - port: 80\n      targetPort: 80\n"
        "- apiVersion: v1\n  kind: Service\n  metadata:\n    name: cut-off\n"
        "[TRUNCATED: 40 lines omitted]"
    )
    nodes_table = (
        "NAME        STATUS        ROLES        AGE\n"
        "vigil-control-plane-1        Ready        control-plane        24m\n"
        "vigil-worker-1        Ready        <none>        24m\n"
    )

    async def kubectl_side_effect(tool, args):
        if tool == "get_pods":
            return "NAMESPACE  NAME  STATUS  READY\n"
        if tool == "get_resource_yaml" and args["kind"] == "Service":
            return truncated_svcs
        if tool == "get_nodes":
            return nodes_table
        return ""

    async def git_side_effect(tool, args):
        return json.dumps({"branch": "main", "path": args["path"], "content": "{}"})

    deps = _make_deps(
        kubectl_side_effect=kubectl_side_effect,
        git_side_effect=git_side_effect,
    )
    snap = await build_cluster_topology(deps, "default")

    assert [s.service_name for s in snap.services] == ["app-backend"]
    assert snap.nodes == ("vigil-control-plane-1", "vigil-worker-1")
    assert any("truncated" in w for w in snap.warnings)


def test_parse_describe_pod_empty_node_does_not_capture_status() -> None:
    from diagnosis.topology import parse_describe_pod

    describe_text = (
        "Name:      internal-worker-688bd665f9-2ts5d\n"
        "Namespace: monitoring\n"
        "Node:      \n"
        "Status:    Pending\n"
        "Events:\n"
        "  5s  Warning  FailedScheduling  0/3 nodes are available\n"
    )
    edge = parse_describe_pod(describe_text, "monitoring")
    assert edge is not None
    assert edge.pod_name == "internal-worker-688bd665f9-2ts5d"
    assert edge.node_name == ""
    assert edge.phase == "Pending"
    assert edge.waiting_reason == "FailedScheduling"


def test_parse_configmap_and_service_consumers() -> None:
    from diagnosis.topology import parse_configmap_consumers, parse_service_consumers

    deployments_yaml = """
apiVersion: v1
kind: List
items:
  - apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: vigil-app
      namespace: default
    spec:
      template:
        metadata:
          labels:
            app: vigil-app
        spec:
          containers:
            - name: vigil-app
              env:
                - name: REQUIRED_API_BASE
                  value: "http://app-backend"
          volumes:
            - name: nginx-config
              configMap:
                name: vigil-app-nginx-config
  - apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: app-backend
      namespace: default
    spec:
      template:
        metadata:
          labels:
            app: app-backend
        spec:
          containers:
            - name: app-backend
"""
    assert parse_configmap_consumers(deployments_yaml, "vigil-app-nginx-config") == (
        "vigil-app",
    )
    assert parse_service_consumers(
        deployments_yaml, "app-backend", {"app": "app-backend"}
    ) == ("app-backend", "vigil-app")


def test_hosts_for_workloads_scheduled_and_pending_fallback() -> None:
    from diagnosis.topology import (
        ClusterTopologySnapshot,
        PodNodeEdge,
        hosts_for_workloads,
    )

    snap = ClusterTopologySnapshot(
        namespace="default",
        pods=(
            PodNodeEdge(
                pod_name="vigil-app-7b9f8c6d5-xk2pq",
                namespace="default",
                node_name="vigil-worker-1",
                owner_kind="",
                owner_name="",
                phase="Running",
                ready=True,
            ),
            PodNodeEdge(
                pod_name="internal-worker-688bd665f9-2ts5d",
                namespace="default",
                node_name="",
                owner_kind="",
                owner_name="",
                phase="Pending",
                ready=False,
            ),
        ),
        services=(),
        nodes=("vigil-worker-1", "vigil-worker-2"),
        sysctl_drifts=(),
    )

    assert hosts_for_workloads(snap, ("vigil-app",)) == ("vigil-worker-1",)
    assert hosts_for_workloads(snap, ("internal-worker",)) == (
        "vigil-worker-1",
        "vigil-worker-2",
    )