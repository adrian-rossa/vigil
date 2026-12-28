"""Deterministic evidence & risk gating for DiagnosisReport routing

Gate LLM self-reported confidence thresholds with three general SRE
safeguards:
1. Fail-closed K8s YAML patch validation
2. Blast-radius-scaled auto-remediation thresholds
3. Three boolean evidence rules tied to Hypothesis/ClusterTopologySnapshot
 (Rule A: verified OS drift rescue; Rule B: unimplicated container deletion cap;
  Rule C: unaddressed host OS drift cap)
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from common.constants import CONFIDENCE_AUTO_THRESHOLD, CONFIDENCE_REVIEW_THRESHOLD
from diagnosis.context import DiagnosisContext
from diagnosis.models import (
    RUNTIME_METADATA_KEYS,
    DiagnosisReport,
    find_patch_structure_errors,
    is_k8s_doc,
    parse_yaml_docs,
)
from diagnosis.topology import hosts_for_workloads
from pydantic_ai.messages import ModelMessage, ToolCallPart

_GIT_COMMIT_ACTIONS = frozenset({"git_commit_k8s", "git_commit_nix"})
_REVERSIBLE_LIVE_ACTIONS = frozenset({"flux_reconcile", "nixos_rebuild"})

CONFIDENCE_REVERSIBLE_AUTO_THRESHOLD: float = 0.60
CONFIDENCE_HIGH_BLAST_AUTO_THRESHOLD: float = 0.80

_OS_VERIFY_TOOLS = frozenset(
    {"get_sysctl", "get_systemd_status", "get_journal", "get_generations"}
)
_SPEC_IGNORE_META_KEYS = RUNTIME_METADATA_KEYS | frozenset(
    {"creationTimestamp", "generation"}
)


@dataclass(frozen=True)
class ConfidenceDecision:
    """Auditable verdict returned by the deterministic evidence & risk gate"""

    tier: Literal["auto", "review", "escalate"]
    raw_confidence: float
    auto_threshold: float
    review_threshold: float
    reasons: tuple[str, ...] = ()


def _is_k8s_manifest(text: str) -> bool:
    if not text.strip():
        return False
    docs = parse_yaml_docs(text)
    return bool(docs) and all(is_k8s_doc(doc) for doc in docs)


def _is_same_manifest(report: DiagnosisReport, ctx: DiagnosisContext) -> bool:
    """True when report targets the same manifest file loaded in DiagnosisContext"""
    if not ctx.declared_yaml.strip():
        return False
    if not report.manifest_path or not ctx.manifest_path:
        return True
    return report.manifest_path.lstrip("./") == ctx.manifest_path.lstrip("./")


def _container_names(docs: Sequence[dict[str, Any]]) -> set[str]:
    names: set[str] = set()
    for doc in docs:
        spec = doc.get("spec")
        if not isinstance(spec, dict):
            continue
        template = spec.get("template")
        if not isinstance(template, dict):
            continue
        pod_spec = template.get("spec")
        if not isinstance(pod_spec, dict):
            continue
        containers = pod_spec.get("containers")
        if not isinstance(containers, list):
            continue
        for container in containers:
            if isinstance(container, dict) and isinstance(container.get("name"), str):
                names.add(container["name"])
    return names


def _declared_subset_of_live(declared: Any, live: Any) -> bool:
    """Return True if every field declared in Git matches its live cluster value"""
    if isinstance(declared, dict):
        if not isinstance(live, dict):
            return False
        for key, val in declared.items():
            if key == "status":
                continue
            if key == "metadata" and isinstance(val, dict):
                live_meta = live.get("metadata")
                if not isinstance(live_meta, dict):
                    return False
                for mkey, mval in val.items():
                    if mkey in _SPEC_IGNORE_META_KEYS:
                        continue
                    if mkey not in live_meta or not _declared_subset_of_live(
                        mval, live_meta[mkey]
                    ):
                        return False
                continue
            if key not in live or not _declared_subset_of_live(val, live[key]):
                return False
        return True
    if isinstance(declared, list):
        if not isinstance(live, list) or len(declared) != len(live):
            return False
        return all(
            _declared_subset_of_live(decl, liv) for decl, liv in zip(declared, live)
        )
    return declared == live


def _spec_diff_is_clean(live_yaml: str, declared_yaml: str) -> bool:
    """Return True when live K8s state already matches all declared Git fields"""
    if not live_yaml.strip() or not declared_yaml.strip():
        return False
    live_docs = parse_yaml_docs(live_yaml)
    declared_docs = parse_yaml_docs(declared_yaml)
    if not live_docs or not declared_docs or len(live_docs) != len(declared_docs):
        return False
    return all(
        _declared_subset_of_live(decl, live)
        for decl, live in zip(declared_docs, live_docs)
    )


def _extract_tool_calls(
    diag_msgs: Sequence[ModelMessage],
) -> list[tuple[str, dict[str, Any]]]:
    calls: list[tuple[str, dict[str, Any]]] = []
    for msg in diag_msgs:
        for part in getattr(msg, "parts", []):
            if not isinstance(part, ToolCallPart):
                continue
            raw_args = part.args
            if isinstance(raw_args, dict):
                args = raw_args
            elif isinstance(raw_args, str):
                try:
                    parsed = json.loads(raw_args)
                    args = parsed if isinstance(parsed, dict) else {}
                except json.JSONDecodeError:
                    args = {}
            else:
                args = {}
            calls.append((part.tool_name, args))
    return calls


def validate_patch_body(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext,
) -> list[str]:
    """Fail-closed K8s YAML patch check before opening a PR"""
    if report.recommended_action != "git_commit_k8s":
        return []

    same_manifest = _is_same_manifest(report, diagnosis_context)
    declared_is_k8s = same_manifest and _is_k8s_manifest(
        diagnosis_context.declared_yaml
    )

    errors = find_patch_structure_errors(
        report, require_patch_body=declared_is_k8s
    )
    if errors or not report.patch_body or not declared_is_k8s:
        return errors

    patch_docs = parse_yaml_docs(report.patch_body) or []
    declared_docs = parse_yaml_docs(diagnosis_context.declared_yaml) or []
    if patch_docs == declared_docs:
        errors.append("patch_no_op_identical_to_declared")

    declared_ids = {
        (doc.get("kind"), (doc.get("metadata") or {}).get("name"))
        for doc in declared_docs
        if isinstance(doc, dict)
    }
    patch_ids = {
        (doc.get("kind"), (doc.get("metadata") or {}).get("name"))
        for doc in patch_docs
        if isinstance(doc, dict)
    }
    if not declared_ids.issubset(patch_ids):
        errors.append("patch_dropped_declared_resource")

    return errors


def _has_verified_os_evidence(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext,
    tool_calls: Sequence[tuple[str, dict[str, Any]]],
) -> bool:
    target_host = report.target_host
    if not target_host:
        return False

    topology = diagnosis_context.topology
    if topology is not None:
        for drift in topology.sysctl_drifts:
            if drift.host != target_host:
                continue
            if (
                not report.discovered_sysctl_key
                or drift.key == report.discovered_sysctl_key
            ):
                return True

    for tool_name, args in tool_calls:
        if tool_name not in _OS_VERIFY_TOOLS:
            continue
        called_host = args.get("host") or args.get("hostname")
        if called_host == target_host:
            return True

    return False


def _removed_unimplicated_containers(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext
) -> set[str]:
    """Return declared containers deleted by patch_body without failure evidence"""
    if (
        report.recommended_action != "git_commit_k8s"
        or not report.patch_body
        or not _is_same_manifest(report, diagnosis_context)
        or not _is_k8s_manifest(diagnosis_context.declared_yaml)
    ):    
        return set()
    declared_docs = parse_yaml_docs(diagnosis_context.declared_yaml) or []
    patch_docs = parse_yaml_docs(report.patch_body) or []
    removed = _container_names(declared_docs) - _container_names(patch_docs)
    if not removed:
        return set()

    pod_status_lower = diagnosis_context.live_pod_status.lower()
    return {name for name in removed if name.lower() not in pod_status_lower}
    

def _target_workload_names(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext,
) -> tuple[str, ...]:
    names: list[str] = []
    if report.resource_name:
        names.append(report.resource_name.strip())
    if not names and _is_k8s_manifest(diagnosis_context.declared_yaml):
        for doc in parse_yaml_docs(diagnosis_context.declared_yaml) or []:
            if isinstance(doc, dict):
                name = (doc.get("metadata") or {}).get("name")
                if isinstance(name, str) and name.strip():
                    names.append(name.strip())
    return tuple(dict.fromkeys(names))


def _has_active_host_os_drift(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext,
) -> bool:
    topology = diagnosis_context.topology
    if topology is None or not topology.sysctl_drifts:
        return False
    workloads = _target_workload_names(report, diagnosis_context)
    target_hosts = set(
        hosts_for_workloads(topology, workloads)
    ) if workloads else set()
    return any(
        (not target_hosts or drift.host in target_hosts)
        for drift in topology.sysctl_drifts
    )


def _consumer_count(
    report: DiagnosisReport,
    consumer_workloads: Sequence[str],
) -> int:
    if consumer_workloads:
        return len(
            {wload.strip() for wload in consumer_workloads if wload.strip()}
        )
    target_name = (report.resource_name or "").strip()
    inferred: set[str] = set()
    for item in report.affected_resources:
        short = item.rsplit("/", 1)[-1].strip()
        if short and short != target_name:
            inferred.add(short)
    return len(inferred)


def _auto_threshold_for(
    report: DiagnosisReport,
    consumer_workloads: Sequence[str],
) -> float:
    action = report.recommended_action
    if action in _REVERSIBLE_LIVE_ACTIONS:
        return CONFIDENCE_REVERSIBLE_AUTO_THRESHOLD
    if action == "git_commit_nix":
        return CONFIDENCE_HIGH_BLAST_AUTO_THRESHOLD
    if (
        action == "git_commit_k8s"
        and report.resource_kind in {"ConfigMap", "Service"}
        and _consumer_count(report, consumer_workloads) > 1
    ):
        return CONFIDENCE_HIGH_BLAST_AUTO_THRESHOLD
    return CONFIDENCE_AUTO_THRESHOLD


def evaluate_confidence_gate(
    report: DiagnosisReport,
    diagnosis_context: DiagnosisContext,
    diag_msgs: Sequence[ModelMessage] = (),
    *,
    consumer_workloads: Sequence[str] = (),
) -> ConfidenceDecision:
    """Apply deterministic patch validation, risk thresholds, SRE evidence rules"""
    raw = float(report.confidence)
    auto_threshold = _auto_threshold_for(report, consumer_workloads)
    review_threshold = CONFIDENCE_REVIEW_THRESHOLD

    if report.recommended_action == "escalate":
        return ConfidenceDecision(
            tier="escalate",
            raw_confidence=raw,
            auto_threshold=auto_threshold,
            review_threshold=review_threshold,
            reasons=("recommended_escalate",),
        )

    patch_errors = validate_patch_body(report, diagnosis_context)
    if patch_errors:
        return ConfidenceDecision(
            tier="escalate",
            raw_confidence=raw,
            auto_threshold=auto_threshold,
            review_threshold=review_threshold,
            reasons=tuple(patch_errors),
        )
    
    reasons: list[str] = []
    tool_calls = _extract_tool_calls(diag_msgs)

    if raw >= auto_threshold:
        tier: Literal["auto", "review", "escalate"] = "auto"
    elif (
        raw >= review_threshold
        and report.recommended_action in _GIT_COMMIT_ACTIONS
    ):
        tier = "review"
    else:
        tier = "escalate"

    # Rule A: Verified OS drift rescue, promote medium confidence nixos_rebuild to auto
    if (
        tier == "escalate"
        and report.recommended_action == "nixos_rebuild"
        and review_threshold <= raw < auto_threshold
        and _has_verified_os_evidence(report, diagnosis_context, tool_calls)
    ):
        tier = "auto"
        reasons.append("verified_os_drift_rescue")

    # Rule B: Container deletion guard, cap at review if deleting unreleated container
    if tier == "auto":
        removed = _removed_unimplicated_containers(report, diagnosis_context)
        if removed:
            tier = "review"
            reasons.append(f"removed_unimplicated_container:{','.join(sorted(removed))}")

    # Rule C: Unaddressed host OS drift guard: cap at review on clean-spec K8s edits
    # when host sysctl drift exists and neither K8s was verified nor OS refuted
    if (
        tier == "auto"
        and report.recommended_action == "git_commit_k8s"
        and _is_same_manifest(report, diagnosis_context)
        and _is_k8s_manifest(diagnosis_context.declared_yaml)
        and _spec_diff_is_clean(
            diagnosis_context.live_yaml, diagnosis_context.declared_yaml
        )
        and _has_active_host_os_drift(report, diagnosis_context)
    ):             
        has_verified_k8s_hyp = any(
            hyp.verified_by_tool and hyp.layer in {
                "k8s", "config", "service_dependency"
            }
            for hyp in report.hypotheses
        )
        has_refuted_os_hyp = any(
            hyp.layer == "os" and bool(hyp.refuting_evidence.strip())
            for hyp in report.hypotheses
        )
        if not has_verified_k8s_hyp and not has_refuted_os_hyp:
            tier = "review"
            reasons.append("unaddressed_host_os_drift")

    return ConfidenceDecision(
        tier=tier,
        raw_confidence=raw,
        auto_threshold=auto_threshold,
        review_threshold=review_threshold,
        reasons=tuple(reasons),
    )
        
    
    