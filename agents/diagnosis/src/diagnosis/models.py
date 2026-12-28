"""Typed contracts for the Diagnosis agent."""

from dataclasses import dataclass
from typing import Any, Literal

import yaml
from common.validators import coerce_null_sentinels, normalize_enum
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_ai.mcp import MCPServerStdio
from pydantic_ai.messages import ModelMessage
from pydantic_ai.usage import RunUsage

_LIVE_ONLY = {"flux_reconcile", "nixos_rebuild"}
_DECLARED = {"git_commit_k8s", "git_commit_nix"}


class DiagnosisRequestBudgetExceeded(Exception):
    """Diagnosis exhausted its model-request budget before producing a report."""

    def __init__(self, usage: RunUsage, messages: list[ModelMessage]) -> None:
        super().__init__("diagnosis request budget exceeded")
        self.usage = usage
        self.messages = messages


class DiagnosisOutputRetryExhausted(Exception):
    """Diagnosis exhausted output-validation retries before producing a report.

    Carries the usage consumed by the failed attempts so the caller can record
    real token cost; a bare re-raise would drop it and report zero.
    """

    def __init__(
        self, usage: RunUsage, messages: list[ModelMessage], cause: Exception
    ) -> None:
        super().__init__(str(cause))
        self.usage = usage
        self.messages = messages


class Hypothesis(BaseModel):
    """One candidate root cause evaluated against cluster or OS evidence"""
    
    layer: Literal["k8s", "os", "service_dependency", "config"] = Field(
        description="Layer where this candidate fault resides"
    )
    component: str = Field(
        description=(
            "Target component (e.g 'Deployment/vigil-app', 'vigil-worker-1', "
            "'Service/app-backend', 'ConfigMap/vigil-app-nginx')"
        )
    )
    supporting_evidence: str = Field(
        description=(
            "Observed log, event, topology, or sysctl evidence "
            "supporting this Hypothesis"
        )
    )
    refuting_evidence: str = Field(
        default="",
        description=(
            "Observed evidence ruling this hypothesis out, "
            "or empty string if not refuted"
        )
    )
    verified_by_tool: bool = Field(
        description=(
            "True if directly verified via a tool call or "
            "pre-fetched DiagnosisContext"
        )
    )

    @model_validator(mode="before")
    @classmethod
    def _normalize_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        updated = dict(data)
        if "layer" in updated:
            updated["layer"] = normalize_enum(updated["layer"])
        if updated.get("refuting_evidence") is None:
            updated["refuting_evidence"] = ""
        return updated


def _require_hypotheses_in_schema(schema: dict[str, Any]) -> None:
    """Require at least one Hypothesis in LLM JSON schema while backwardscompatible"""
    required = list(schema.get("required", []))
    if "hypotheses" not in required:
        required.insert(0, "hypotheses")
    schema["required"] = required
    hyp_prop = schema.get("properties", {}).get("hypotheses")
    if isinstance(hyp_prop, dict):
        hyp_prop["minItems"] = 1


class DiagnosisReport(BaseModel):
    """Structured output from the Diagnosis agent."""

    model_config = ConfigDict(json_schema_extra=_require_hypotheses_in_schema)

    hypotheses: list[Hypothesis] = Field(
        default_factory=list,
        description=(
            "Candidate root causes evaluated before concluding (at least 1; "
            "at least 2 across K8s and OS/upstream layers when diff is empty)"
        ),
    )
    root_cause: str = Field(
        description=(
            "Concise root cause(s), not symptoms; include every independent defect "
            "when multiple exist in the same manifest"
        )
    )
    root_cause_component: str = Field(
        description="Deployment/pod/image at fault (e.g., '<deployment>:<bad-tag>')"
    )
    severity: str = Field(pattern="^(low|medium|high|critical)$")
    affected_resources: list[str] = Field(
        description="Exact resource names from kubectl output, including namespace"
    )
    evidence: str = Field(
        description=(
            "Verbatim log line(s) or event(s) proving each root cause "
            "(semicolon- or newline-separated if multiple)"
        )
    )
    drift_classification: Literal[
        "live_only_drift",
        "declared_drift",
        "both_drift",
        "no_drift",
    ] = Field(
        description=(
            "Direction of drift. live_only_drift: cluster mutated, git is correct."
            " declared_drift: git itself has the wrong value."
            " both_drift or no_drift: escalate."
        )
    )
    recommended_action: Literal[
        "flux_reconcile",
        "git_commit_k8s",
        "nixos_rebuild",
        "git_commit_nix",
        "escalate",
    ]
    confidence: float = Field(ge=0.0, le=1.0)
    target_host: str | None = Field(
        default=None,
        description=(
            "NixOS hostname for OS tools."
            " Required when recommended_action is 'nixos_rebuild' or 'git_commit_nix'."
        ),
    )
    manifest_path: str | None = Field(
        default=None,
        description=(
            "Repo-relative path to the manifest file the patch_body should overwrite"
        ),
    )
    resource_kind: str | None = Field(
        default=None,
        description="K8s resource kind (e.g. Deployment). Required for git_commit_k8s.",
    )
    resource_name: str | None = Field(
        default=None,
        description="Kubernetes resource name. Required for git_commit_k8s.",
    )
    resource_namespace: str | None = Field(
        default=None,
        description="Kubernetes resource namespace. Required for git_commit_k8s.",
    )
    patch_body: str | None = Field(
        default=None,
        description=(
            "Full replacement manifest YAML for git_commit_k8s and git_commit_nix;"
            " null for flux_reconcile / nixos_rebuild / escalate."
        ),
    )
    additional_faults_addressed: list[str] = Field(
        default_factory=list,
        description=(
            "Secondary independent defects in the same manifest also fixed in "
            "patch_body (empty list when only a single defect is present)"
        ),
    )
    discovered_sysctl_key: str | None = Field(
        default=None,
        description=(
            "The kernel parameter identified as drifted: its live value diverges"
            " from the declared boot.kernel.sysctl entry. Populate when"
            " recommended_action is nixos_rebuild and the root cause is a runtime"
            " sysctl drift, so recovery can be verified against the declared value."
        ),
    )

    @model_validator(mode="before")
    @classmethod
    def _coerce_null_sentinels(cls, data: Any) -> Any:
        return coerce_null_sentinels(cls, data)

    @model_validator(mode="before")
    @classmethod
    def _normalize_severity(cls, data: Any) -> Any:
        if isinstance(data, dict) and "severity" in data:
            data = {**data, "severity": normalize_enum(data["severity"])}
        return data

    @model_validator(mode="after")
    def _drift_action_consistent(self) -> "DiagnosisReport":
        dc = self.drift_classification
        action = self.recommended_action
        if dc == "live_only_drift" and action not in _LIVE_ONLY:
            raise ValueError(
                f"Inconsistent: drift_classification='live_only_drift' with"
                f" recommended_action='{action}'. Either change"
                f" drift_classification to 'declared_drift' / 'both_drift' /"
                f" 'no_drift' to match the action, or change recommended_action"
                f" to 'flux_reconcile' / 'nixos_rebuild' to match the"
                f" classification. Re-examine the diff before deciding."
            )
        if dc == "declared_drift" and action not in _DECLARED:
            raise ValueError(
                f"Inconsistent: drift_classification='declared_drift' with"
                f" recommended_action='{action}'. Either change"
                f" drift_classification to 'live_only_drift' / 'both_drift' /"
                f" 'no_drift' to match the action, or change recommended_action"
                f" to 'git_commit_k8s' / 'git_commit_nix' to match the"
                f" classification. Re-examine the diff before deciding."
            )
        if dc in {"both_drift", "no_drift"} and action != "escalate":
            raise ValueError(
                f"Inconsistent: drift_classification='{dc}' with"
                f" recommended_action='{action}'. Either change"
                f" drift_classification to 'live_only_drift' or 'declared_drift'"
                f" to match the action, or change recommended_action to"
                f" 'escalate' to match the classification."
                f" Re-examine the diff before deciding."
            )
        return self

    @model_validator(mode="after")
    def _patch_fields_consistent(self) -> "DiagnosisReport":
        action = self.recommended_action
        has_any = any(
            f is not None
            for f in [
                self.resource_kind,
                self.resource_name,
                self.resource_namespace,
                self.patch_body,
            ]
        )
        if action not in {"git_commit_k8s", "git_commit_nix"} and has_any:
            raise ValueError(
                f"patch fields (resource_kind, resource_name, resource_namespace,"
                f" patch_body) must be null when recommended_action='{action}'."
            )
        return self


RUNTIME_METADATA_KEYS = frozenset(
    {"uid", "resourceVersion", "managedFields", "selfLink"}
)


def parse_yaml_docs(text: str) -> list[Any] | None:
    """Parse multi-doc YAML into non-None documents, or None on syntax error"""
    try:
        return [doc for doc in yaml.safe_load_all(text) if doc is not None]
    except yaml.YAMLError:
        return None


def is_k8s_doc(doc: object) -> bool:
    if not isinstance(doc, dict):
        return False
    if not doc.get("apiVersion") or not doc.get("kind"):
        return False
    if doc.get("kind") == "Kustomization":
        return True
    metadata = doc.get("metadata")
    return isinstance(metadata, dict) and bool(metadata.get("name"))


def _has_runtime_fields(doc: dict[str, Any]) -> bool:
    if "status" in doc:
        return True
    metadata = doc.get("metadata")
    return isinstance(metadata, dict) and any(
        key in metadata for key in RUNTIME_METADATA_KEYS
    )


def find_patch_structure_errors(
    report: DiagnosisReport,
    *,
    require_patch_body: bool = False,
) -> list[str]:
    """Return structural K8s YAML errors for git_commit_k8s"""
    if report.recommended_action != "git_commit_k8s":
        return []

    if report.patch_body is None or not report.patch_body.strip():
        return ["missing_patch_body"] if require_patch_body else []

    patch_docs = parse_yaml_docs(report.patch_body)
    if patch_docs is None:
        return ["invalid_patch_yaml"]
    if not patch_docs or not all(isinstance(doc, dict) for doc in patch_docs):
        return ["patch_not_mapping"]

    errors: list[str] = []
    if any(_has_runtime_fields(doc) for doc in patch_docs):
        errors.append("patch_contains_runtime_fields")

    if (report.resource_kind or report.resource_name) and not all(
        is_k8s_doc(doc) for doc in patch_docs
    ):
        errors.append("patch_missing_k8s_identity")

    return errors



@dataclass(frozen=True)
class DiagnosisDeps:
    """Exposes kubectl-mcp, nixos-mcp, git-mcp, and flux-mcp to the diagnosis agent.

    The orchestrator opens the git-mcp session with clone_repo before
    diagnosis, so read_file is available for declared-state lookups. nixos-mcp
    is the typed NixOS interface for OS-layer observation. flux-mcp provides
    read access to Kustomization state.
    """

    kubectl_mcp: MCPServerStdio
    nixos_mcp: MCPServerStdio
    git_mcp: MCPServerStdio
    flux_mcp: MCPServerStdio
    run_id: str
