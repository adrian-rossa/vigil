"""Unit tests for Milestone 4: Hypothesis schema,
  patch validation, and confidence gating."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("LLM_MODEL_NAME", "test-model")
os.environ.setdefault("OLLAMA_BASE_URL", "http://localhost:1/v1")
os.environ.setdefault("OLLAMA_API_KEY", "sk-test")

from diagnosis.agent import _validate_diagnosis_report
from diagnosis.context import DiagnosisContext
from diagnosis.models import (
    DiagnosisReport,
    Hypothesis,
    find_patch_structure_errors,
)
from diagnosis.topology import ClusterTopologySnapshot, PodNodeEdge, SysctlDriftItem
from orchestrator.confidence import evaluate_confidence_gate
from pydantic_ai.exceptions import ModelRetry
from pydantic_ai.messages import ModelResponse, ToolCallPart

_DECLARED_DEPLOYMENT = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: vigil-app
  namespace: default
spec:
  replicas: 1
  template:
    spec:
      containers:
        - name: vigil-app
          image: ghcr.io/example/vigil-app:v1
        - name: mem-load
          image: ghcr.io/example/mem-load:v1
"""

_LIVE_DEPLOYMENT_CLEAN = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: vigil-app
  namespace: default
  uid: "abc-123"
  resourceVersion: "42"
  creationTimestamp: "2026-12-28T10:00:00Z"
  generation: 2
spec:
  replicas: 1
  progressDeadlineSeconds: 600
  template:
    spec:
      dnsPolicy: ClusterFirst
      containers:
        - name: vigil-app
          image: ghcr.io/example/vigil-app:v1
          imagePullPolicy: IfNotPresent
        - name: mem-load
          image: ghcr.io/example/mem-load:v1
          imagePullPolicy: IfNotPresent
status:
  availableReplicas: 1
"""

_PATCH_UPDATED_IMAGE = _DECLARED_DEPLOYMENT.replace(":v1", ":v2", 1)

_PATCH_REMOVED_SIDECAR = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: vigil-app
  namespace: default
spec:
  replicas: 1
  template:
    spec:
      containers:
        - name: vigil-app
          image: ghcr.io/example/vigil-app:v1
"""


def _hyp(
    layer: str = "k8s",
    *,
    component: str = "Deployment/vigil-app",
    supporting: str = "pod logs show error",
    refuting: str = "",
    verified: bool = True,
) -> Hypothesis:
    return Hypothesis(
        layer=layer,
        component=component,
        supporting_evidence=supporting,
        refuting_evidence=refuting,
        verified_by_tool=verified,
    )


def _ctx(
    *,
    manifest_path: str = "apps/vigil-app.yaml",
    live_yaml: str = _LIVE_DEPLOYMENT_CLEAN,
    declared_yaml: str = _DECLARED_DEPLOYMENT,
    live_pod_status: str = "vigil-app-abc-123 1/2 Running",
    topology: ClusterTopologySnapshot | None = None,
) -> DiagnosisContext:
    return DiagnosisContext(
        source_branch="main",
        manifest_path=manifest_path,
        live_yaml=live_yaml,
        declared_yaml=declared_yaml,
        diff="",
        live_pod_status=live_pod_status,
        topology=topology,
    )


def _k8s_report(**overrides: object) -> DiagnosisReport:
    fields: dict[str, object] = {
        "hypotheses": [_hyp()],
        "root_cause": "wrong image tag",
        "root_cause_component": "Deployment/vigil-app",
        "severity": "high",
        "affected_resources": ["default/vigil-app"],
        "evidence": "Failed to pull image",
        "drift_classification": "declared_drift",
        "recommended_action": "git_commit_k8s",
        "confidence": 0.9,
        "manifest_path": "apps/vigil-app.yaml",
        "resource_kind": "Deployment",
        "resource_name": "vigil-app",
        "resource_namespace": "default",
        "patch_body": _PATCH_UPDATED_IMAGE,
    }
    fields.update(overrides)
    return DiagnosisReport(**fields)


def _os_report(**overrides: object) -> DiagnosisReport:
    fields: dict[str, object] = {
        "hypotheses": [_hyp("os", component="vigil-worker-1")],
        "root_cause": "sysctl port range drift",
        "root_cause_component": "vigil-worker-1",
        "severity": "high",
        "affected_resources": ["vigil-worker-1"],
        "evidence": "net.ipv4.ip_local_port_range = 32768 32775",
        "drift_classification": "live_only_drift",
        "recommended_action": "nixos_rebuild",
        "confidence": 0.5,
        "target_host": "vigil-worker-1",
        "discovered_sysctl_key": "net.ipv4.ip_local_port_range",
    }
    fields.update(overrides)
    return DiagnosisReport(**fields)


def _os_topology(drift_host: str = "vigil-worker-1") -> ClusterTopologySnapshot:
    return ClusterTopologySnapshot(
        namespace="default",
        pods=(
            PodNodeEdge(
                pod_name="vigil-app-abc12-xyz99",
                namespace="default",
                node_name="vigil-worker-1",
                owner_kind="Deployment",
                owner_name="vigil-app",
                phase="Running",
                ready=False,
            ),
        ),
        services=(),
        nodes=("vigil-worker-1", "vigil-worker-2"),
        sysctl_drifts=(
            SysctlDriftItem(
                host=drift_host,
                key="net.ipv4.ip_local_port_range",
                declared="32768 60999",
                live="32768 32775",
                source_file="infra/nixos/modules/k3s/agent.nix",
            ),
        ),
    )


# --- Step 4.1: Hypothesis schema & diagnosis output validator ---


def test_diagnosis_report_schema_requires_hypotheses_before_root_cause() -> None:
    schema = DiagnosisReport.model_json_schema()
    props = list(schema["properties"].keys())
    assert props.index("hypotheses") < props.index("root_cause")
    assert "hypotheses" in schema["required"]
    assert schema["properties"]["hypotheses"]["minItems"] == 1


def test_hypothesis_normalizes_layer_and_null_refuting_evidence() -> None:
    h = Hypothesis(
        layer=" OS ",
        component="vigil-worker-1",
        supporting_evidence="sysctl mismatch",
        refuting_evidence=None,  # type: ignore[arg-type]
        verified_by_tool=True,
    )
    assert h.layer == "os"
    assert h.refuting_evidence == ""


def test_validate_diagnosis_report_retries_empty_hypotheses() -> None:
    report = _k8s_report(hypotheses=[])
    with pytest.raises(ModelRetry, match="hypotheses"):
        _validate_diagnosis_report(None, report)  # type: ignore[arg-type]


def test_validate_diagnosis_report_retries_runtime_fields_in_patch() -> None:
    report = _k8s_report(patch_body=_LIVE_DEPLOYMENT_CLEAN)
    with pytest.raises(ModelRetry, match="runtime-only fields"):
        _validate_diagnosis_report(None, report)  # type: ignore[arg-type]


def test_find_patch_structure_errors_allows_creation_timestamp_and_kustomization() -> (
    None
):
    kustomization_yaml = (
        "apiVersion: kustomize.config.k8s.io/v1beta1\n"
        "kind: Kustomization\n"
        "resources:\n"
        "  - vigil-app.yaml\n"
    )
    report_kust = _k8s_report(
        resource_kind="Kustomization",
        resource_name=None,
        patch_body=kustomization_yaml,
    )
    assert find_patch_structure_errors(report_kust, require_patch_body=True) == []

    with_ts = _PATCH_UPDATED_IMAGE.replace(
        "  namespace: default\n",
        "  namespace: default\n  creationTimestamp: null\n",
    )
    assert (
        find_patch_structure_errors(
            _k8s_report(patch_body=with_ts), require_patch_body=True
        )
        == []
    )


# --- Step 4.2: Pre-flight fail-closed patch validation ---


def test_gate_escalates_on_noop_patch_same_manifest() -> None:
    decision = evaluate_confidence_gate(
        _k8s_report(patch_body=_DECLARED_DEPLOYMENT),
        _ctx(),
    )
    assert decision.tier == "escalate"
    assert "patch_no_op_identical_to_declared" in decision.reasons


def test_gate_escalates_on_dropped_resource_in_multidoc_manifest() -> None:
    multidoc = (
        _DECLARED_DEPLOYMENT
        + "---\n"
        + "apiVersion: v1\nkind: Service\nmetadata:\n  name: app-backend\n"
    )
    decision = evaluate_confidence_gate(
        _k8s_report(patch_body=_PATCH_UPDATED_IMAGE),
        _ctx(declared_yaml=multidoc, live_yaml=multidoc),
    )
    assert decision.tier == "escalate"
    assert "patch_dropped_declared_resource" in decision.reasons


def test_gate_allows_cross_file_patch_without_false_rejection() -> None:
    cm_patch = (
        "apiVersion: v1\n"
        "kind: ConfigMap\n"
        "metadata:\n"
        "  name: vigil-app-nginx-config\n"
        "  namespace: default\n"
        "data:\n"
        "  nginx.conf: 'proxy_pass http://app-backend;'\n"
    )
    report = _k8s_report(
        manifest_path="apps/vigil-app-nginx-config.yaml",
        resource_kind="ConfigMap",
        resource_name="vigil-app-nginx-config",
        patch_body=cm_patch,
        confidence=0.85,
    )
    decision = evaluate_confidence_gate(
        report, _ctx(), consumer_workloads=("vigil-app",)
    )
    assert decision.tier == "auto"
    assert decision.reasons == ()


def test_gate_skips_yaml_validation_for_git_commit_nix() -> None:
    report = DiagnosisReport(
        hypotheses=[_hyp("os", component="vigil-worker-1")],
        root_cause="bad nixos sysctl",
        root_cause_component="vigil-worker-1",
        severity="high",
        affected_resources=["vigil-worker-1"],
        evidence="declared wrong sysctl",
        drift_classification="declared_drift",
        recommended_action="git_commit_nix",
        confidence=0.85,
        target_host="vigil-worker-1",
        manifest_path="infra/nixos/hosts/vigil-worker-1/default.nix",
        patch_body=(
            '{ boot.kernel.sysctl."net.ipv4.ip_local_port_range" = "32768 60999"; }'
        ),
    )
    decision = evaluate_confidence_gate(
        report, _ctx(declared_yaml="{}", live_yaml="{}")
    )
    assert decision.tier == "auto"
    assert decision.auto_threshold == 0.80


# --- Blast-radius thresholds ---


def test_blast_radius_thresholds() -> None:
    ctx = _ctx()

    # Reversible live drift (0.60)
    d_os = evaluate_confidence_gate(_os_report(confidence=0.62), ctx)
    assert d_os.tier == "auto"
    assert d_os.auto_threshold == 0.60

    # Single leaf workload (0.70)
    assert evaluate_confidence_gate(_k8s_report(confidence=0.72), ctx).tier == "auto"
    assert evaluate_confidence_gate(_k8s_report(confidence=0.65), ctx).tier == "review"

    # Shared ConfigMap (>1 consumer -> 0.80) vs single consumer (0.70)
    cm_report = _k8s_report(
        manifest_path="apps/shared-cm.yaml",
        resource_kind="ConfigMap",
        resource_name="shared-cm",
        patch_body="apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: shared-cm\n",
        confidence=0.75,
    )
    shared = evaluate_confidence_gate(
        cm_report, ctx, consumer_workloads=("vigil-app", "worker-app")
    )
    assert shared.tier == "review"
    assert shared.auto_threshold == 0.80

    single = evaluate_confidence_gate(
        cm_report, ctx, consumer_workloads=("vigil-app",)
    )
    assert single.tier == "auto"
    assert single.auto_threshold == 0.70


# --- Rules A, B, C ---


def test_rule_a_verified_os_drift_rescues_medium_confidence_nixos_rebuild() -> None:
    # Rescued via topology sysctl_drifts
    d_topo = evaluate_confidence_gate(
        _os_report(confidence=0.50), _ctx(topology=_os_topology())
    )
    assert d_topo.tier == "auto"
    assert "verified_os_drift_rescue" in d_topo.reasons

    # Rescued via OS read tool call in diag_msgs
    os_msg = ModelResponse(
        parts=[
            ToolCallPart(
                "get_sysctl",
                {"host": "vigil-worker-1", "key": "net.ipv4.ip_local_port_range"},
            )
        ]
    )
    d_tool = evaluate_confidence_gate(_os_report(confidence=0.50), _ctx(), [os_msg])
    assert d_tool.tier == "auto"
    assert "verified_os_drift_rescue" in d_tool.reasons

    # Unverified medium confidence still escalates
    assert evaluate_confidence_gate(
        _os_report(confidence=0.50), _ctx()
    ).tier == "escalate"

    # Below review floor (< 0.40) never rescued even if drift exists
    assert (
        evaluate_confidence_gate(
            _os_report(confidence=0.30), _ctx(topology=_os_topology())
        ).tier
        == "escalate"
    )


def test_rule_b_caps_unimplicated_container_deletion_at_review() -> None:
    report = _k8s_report(confidence=0.95, patch_body=_PATCH_REMOVED_SIDECAR)
    capped = evaluate_confidence_gate(
        report, _ctx(live_pod_status="vigil-app-abc 1/2 Running")
    )
    assert capped.tier == "review"
    assert "removed_unimplicated_container:mem-load" in capped.reasons

    # Allowed if cluster pod/event output actually implicates that container
    allowed = evaluate_confidence_gate(
        report, _ctx(
            live_pod_status="Warning BackOff spec.containers{mem-load} OOMKilled"
        )
    )
    assert allowed.tier == "auto"


def test_rule_c_caps_unaddressed_host_os_drift_and_allows_verified_k8s() -> None:
    topo = _os_topology(drift_host="vigil-worker-1")

    # Clean-spec K8s edit without verified K8s hypothesis or OS refutation 
    # -> capped at review
    unverified = _k8s_report(
        confidence=0.95,
        hypotheses=[_hyp("k8s", verified=False)],
    )
    d_cap = evaluate_confidence_gate(unverified, _ctx(topology=topo))
    assert d_cap.tier == "review"
    assert "unaddressed_host_os_drift" in d_cap.reasons

    # Verified K8s hypothesis (e.g., cross-pair-1 K8s fault) -> stays auto
    verified_k8s = _k8s_report(confidence=0.95, hypotheses=[_hyp("k8s", verified=True)])
    assert evaluate_confidence_gate(verified_k8s, _ctx(topology=topo)).tier == "auto"

    # Refuted OS hypothesis -> stays auto
    refuted_os = _k8s_report(
        confidence=0.95,
        hypotheses=[
            _hyp("k8s", verified=False),
            _hyp(
                "os", component="vigil-worker-1",
                refuting="sysctl drift unrelated", 
                verified=True
            ),
        ],
    )
    assert evaluate_confidence_gate(refuted_os, _ctx(topology=topo)).tier == "auto"

    # Drift on a different node where vigil-app is NOT scheduled -> stays auto
    other_node_topo = _os_topology(drift_host="vigil-worker-2")
    assert evaluate_confidence_gate(
        unverified, _ctx(topology=other_node_topo)
    ).tier == "auto"