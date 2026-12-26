"""Cross layer cluster topology snapshot for diagnosis context.

Maps Kubernetes workloads in a namespace to their Services/Endpoints,
scheduled NixOS nodes, and live-vs-declared OS sysctl drift derived 
strictly from the Git repos NixOS configuration.
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import yaml
from common.mcp_call import call_tool

from .models import DiagnosisDeps

log = logging.getLogger(__name__)

# map roles to their config files
_ROLE_NIX_MODULES: dict[str, tuple[str, ...]] = {
    "worker": ("infra/nixos/modules/k3s/agent.nix",),
    "control-plane": ("infra/nixos/modules/k3s/server.nix",),
}

_SYSCTL_BLOCK_RE = re.compile(
    r"boot\.kernel\.sysctl\s*=\s*(?:(?:lib\.)?mk\w+\s*)?\{([^}]*)\}",
    re.DOTALL,
)
_SYSCTL_ENTRY_RE = re.compile(r'"([A-Za-z0-9_.-]+)"\s*=\s*([^;]+);')
_SYSCTL_DOTTED_RE = re.compile(
    r'boot\.kernel\.sysctl\."([A-Za-z0-9_.-]+)"\s*=\s*([^;]+);'
)
_NIX_WRAPPER_RE = re.compile(
    r"^(?:(?:lib\.)?mk(?:Default|Force)\s+|(?:lib\.)?mkOverride\s+\d+\s+)"
)

_POD_RS_SUFFIX_RE = re.compile(r"-[a-z0-9]{5,10}-[a-z0-9]{5}$")
_POD_ORDINAL_SUFFIX_RE = re.compile(r"-\d+$")

_READY_RATIO_RE = re.compile(r"^(\d+)/(\d+)$")
_POD_MAX_DESCRIBE = 12

@dataclass(frozen=True)
class PodNodeEdge:
    """Scheduling and container health edge from a Pod to its Host node"""

    pod_name: str
    namespace: str
    node_name: str
    owner_kind: str
    owner_name: str
    phase: str
    ready: bool
    waiting_reason: str | None = None

@dataclass(frozen=True)
class ServiceTargetEdge:
    """Routing edge from a Service to its endpoints"""

    service_name: str
    namespace: str
    selector: dict[str, str]
    ports: tuple[str, ...]
    ready_endpoints: int
    not_ready_endpoints: int

@dataclass(frozen=True)
class SysctlDriftItem:
    """Detected mismatch between a hosts live sysctl and declared Git value"""

    host: str
    key: str
    declared: str
    live: str
    source_file: str

@dataclass(frozen=True)
class ClusterTopologySnapshot:
    """Deterministic crosslayer graph snapshot for a namespace (overview)"""

    namespace: str
    pods: tuple[PodNodeEdge, ...]
    services: tuple[ServiceTargetEdge, ...]
    nodes: tuple[str, ...]
    sysctl_drifts: tuple[SysctlDriftItem, ...]
    warnings: tuple[str, ...] = ()


def _extract_text(result: object) -> str:
    """Convert an MCP direct_call_tool response into plain string"""
    if isinstance(result, str):
        stripped = result.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            try:
                parsed = json.loads(stripped)
            except json.JSONDecodeError:
                return result
            if isinstance(parsed, dict):
                for key in ("content", "text", "output"):
                    if key in parsed:
                        return _extract_text(parsed[key])
        return result
    if isinstance(result, dict):
        for key in ("content", "text", "output"):
            if key in result:
                return _extract_text(result[key])
        return str(result)
    if isinstance(result, list):
        return "\n".join(_extract_text(item) for item in result)
    return str(result)


def normalize_sysctl_value(raw: str) -> str:
    """Normalize a live or declared sysctl value for equality comparison"""
    text = raw.strip()
    if "=" in text:
        _, _, text = text.rpartition("=")
        text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {'"', "'"}:
        text = text[1:-1]
    return " ".join(text.split())


def clean_nix_sysctl_expr(expr: str) -> str:
    """Strip Nix comments, mkDefault/mkForce wrappers, and outer parens"""
    lines = [line.split("#", 1)[0] for line in expr.splitlines()]
    cleaned = " ".join(part.strip() for part in lines if part.strip()).strip()
    cleaned = _NIX_WRAPPER_RE.sub("", cleaned).strip()
    while cleaned.startswith("(") and cleaned.endswith(")"):
        cleaned = cleaned[1:-1].strip()
    return normalize_sysctl_value(cleaned)


def parse_declared_sysctls(nix_text: str) -> dict[str, str]:
    """Extract all boot.kernel.sysctl key/value pairs declared in a Nix file"""
    declared: dict[str, str] = {}
    for block_match in _SYSCTL_BLOCK_RE.finditer(nix_text):
        block = block_match.group(1)
        for entry_match in _SYSCTL_ENTRY_RE.finditer(block):
            key = entry_match.group(1)
            val = clean_nix_sysctl_expr(entry_match.group(2))
            if val:
                declared[key] = val
    for dotted_match in _SYSCTL_DOTTED_RE.finditer(nix_text):
        key = dotted_match.group(1)
        val = clean_nix_sysctl_expr(dotted_match.group(2))
        if val:
            declared[key] = val
    return declared


def _load_yaml_items(
    raw_yaml: str, 
    expected_kind: str,
    warnings: list[str] | None = None,
) -> list[dict]:
    """Parse a kubectl List or single-resource YAML into a list of item dicts"""
    if not raw_yaml.strip():
        return []
    truncated = "[TRUNCATED:" in raw_yaml
    cleaned = raw_yaml.split("[TRUNCATED:", 1)[0] if truncated else raw_yaml
    if truncated and warnings is not None:
        warnings.append(
            f"kubectl {expected_kind} YAML truncated at 4KB: partial parse"
        )
    try:
        data = yaml.safe_load(cleaned)
    except yaml.YAMLError:
        recovered: list[dict] = []
        parts = re.split(r"\n-\s+(?=apiVersion:)", cleaned)
        chunks = parts[1:-1] if truncated else parts[1:]
        for chunk in chunks:
            try:
                item = yaml.safe_load(chunk)
            except yaml.YAMLError:
                continue
            if isinstance(item, dict) and item.get("kind") == expected_kind:
                recovered.append(item)
        if not recovered and warnings is not None and not truncated:
            warnings.append(f"failed to parse {expected_kind} YAML")
        return recovered
    if not isinstance(data, dict):
        return []
    if data.get("kind") == expected_kind:
        return [] if truncated else [data]
    items = data.get("items")
    if not isinstance(items, list):
        return []
    parsed = [item for item in items if isinstance(item, dict)]
    return parsed[:-1] if truncated and parsed else parsed


def parse_pod_node_edges(pod_list_yaml: str, namespace: str) -> list[PodNodeEdge]:
    """Parse get_resource_yaml(kind='Pod', name='') into PodNodeEdge items"""
    edges: list[PodNodeEdge] = []
    for pod in _load_yaml_items(pod_list_yaml, "Pod"):
        meta = pod.get("metadata") or {}
        spec = pod.get("spec") or {}
        status = pod.get("status") or {}

        pod_name = str(meta.get("name") or "")
        if not pod_name:
            continue
        pod_ns = str(meta.get("namespace") or namespace)
        node_name = str(spec.get("nodeName") or "")

        owners = meta.get("ownerReferences") or []
        first_owner = owners[0] if owners and isinstance(owners[0], dict) else {}
        owner_kind = str(first_owner.get("kind") or "")
        owner_name = str(first_owner.get("name") or "")

        phase = str(status.get("phase") or "Unknown")
        c_statuses = status.get("containerStatuses") or []
        ready = bool(c_statuses) and all(
            bool(
                c_status.get("ready")
            ) for c_status in c_statuses if isinstance(c_status, dict)
        )

        waiting_reason: str | None = None
        all_statuses = list(status.get("initContainerStatuses") or []) + list(
            c_statuses
        )
        for c_status in all_statuses:
            if not isinstance(c_status, dict):
                continue
            state = c_status.get("state") or {}
            waiting = state.get("waiting") or {}
            if waiting.get("reason"):
                waiting_reason = str(waiting["reason"])
                break
        if waiting_reason is None and not ready:
            for c_status in all_statuses:
                if not isinstance(c_status, dict):
                    continue
                term = (c_status.get("lastState") or {}).get("terminated") or {}
                if term.get("reason"):
                    waiting_reason = str(term["reason"])
                    break

        edges.append(
            PodNodeEdge(
                pod_name=pod_name,
                namespace=pod_ns,
                node_name=node_name,
                owner_kind=owner_kind,
                owner_name=owner_name,
                phase=phase,
                ready=ready,
                waiting_reason=waiting_reason,
            )
        )
    return edges


def parse_get_pods_table(text: str) -> list[tuple[str, str, bool]]:
    """Parse kubectl-mcp ``get_pods`` table into ``(pod_name, phase, ready)`` tuples"""
    rows: list[tuple[str, str, bool]] = []
    for raw_line in text.splitlines():
        tokens = raw_line.split()
        if len(tokens) < 4 or tokens[0].upper() == "NAMESPACE":
            continue
        ratio = _READY_RATIO_RE.match(tokens[3])
        if not ratio:
            continue
        num, den = int(ratio.group(1)), int(ratio.group(2))
        ready = den > 0 and num == den and tokens[2] in {"Running", "Succeeded"}
        rows.append((tokens[1], tokens[2], ready))
    rows.sort(key=lambda r: (r[2], r[0]))
    return rows


def parse_describe_pod(
    text: str,
    namespace: str,
    *,
    fallback_name: str = "",
) -> PodNodeEdge | None:
    """Parse kubectl-mcp ``describe_pod`` text into a PodNodeEdge"""
    name_m = re.search(r"^Name:[ \t]+(\S+)", text, re.MULTILINE)
    pod_name = name_m.group(1) if name_m else fallback_name
    if not pod_name:
        return None
    ns_m = re.search(r"^Namespace:[ \t]+(\S+)", text, re.MULTILINE)
    pod_ns = ns_m.group(1) if ns_m else namespace

    node_m = re.search(r"^Node:[ \t]+(\S+)", text, re.MULTILINE)
    raw_node = node_m.group(1) if node_m else ""
    node_name = "" if raw_node in {"", "<none>"} else raw_node.split("/", 1)[0]

    status_m = re.search(r"^Status:[ \t]+(\S+)", text, re.MULTILINE)
    phase = status_m.group(1) if status_m else "Unknown"

    ready_vals = re.findall(r"Ready=(true|false)", text, re.IGNORECASE)
    ready = bool(ready_vals) and all(v.lower() == "true" for v in ready_vals)

    waiting_reason: str | None = None
    if not ready and "Events:" in text:
        events_part = text.split("Events:", 1)[1]
        warn_reasons = re.findall(
            r"^\s+\S+\s+Warning\s+(\S+)", events_part, re.MULTILINE
        )
        if warn_reasons:
            waiting_reason = warn_reasons[-1]

    return PodNodeEdge(
        pod_name=pod_name,
        namespace=pod_ns,
        node_name=node_name,
        owner_kind="",
        owner_name="",
        phase=phase,
        ready=ready,
        waiting_reason=waiting_reason,
    )


def parse_get_nodes_table(text: str) -> list[str]:
    """Parse kubectl-mcp ``get_nodes`` table into sorted node names"""
    nodes: list[str] = []
    saw_header = False
    for raw_line in text.splitlines():
        tokens = raw_line.split()
        if not tokens:
            continue
        if not saw_header:
            if tokens[0].upper() == "NAME" and "STATUS" in (
                t.upper() for t in tokens[1:]
            ):
                saw_header = True
            continue
        nodes.append(tokens[0])
    return sorted(set(nodes))



def parse_service_target_edges(
    service_list_yaml: str,
    endpoints_list_yaml: str,
    namespace: str,
    *,
    warnings: list[str] | None = None
) -> list[ServiceTargetEdge]:
    """Combine Service and Endpoints List YAML into ServiceTargetEdge items"""
    ep_counts: dict[str, tuple[int, int]] = {}
    for endpoint in _load_yaml_items(
        endpoints_list_yaml, "Endpoints", warnings=warnings
    ):
        name = str((endpoint.get("metadata") or {}).get("name") or "")
        if not name:
            continue
        ready_total = 0
        not_ready_total = 0
        for subset in endpoint.get("subsets") or []:
            if not isinstance(subset, dict):
                continue
            ready_total += len(subset.get("addresses") or [])
            not_ready_total += len(subset.get("notReadyAddresses") or [])
        ep_counts[name] = (ready_total, not_ready_total)

    edges: list[ServiceTargetEdge] = []
    for svc in _load_yaml_items(service_list_yaml, "Service", warnings=warnings):
        meta = svc.get("metadata") or {}
        spec = svc.get("spec") or {}
        name = str(meta.get("name") or "")
        if not name:
            continue
        svc_ns = str(meta.get("namespace") or namespace)

        raw_selector = spec.get("selector") or {}
        selector = (
            {str(key): str(value) for key, value in raw_selector.items()}
            if isinstance(raw_selector, dict)
            else {}
        )
        ports_list: list[str] = []
        for port_entry in spec.get("ports") or []:
            if not isinstance(port_entry, dict):
                continue
            port = port_entry.get("port")
            target = port_entry.get("targetPort", port)
            ports_list.append(f"{port}->{target}")

        ready_cnt, not_ready_cnt = ep_counts.get(name, (0, 0))
        edges.append(
            ServiceTargetEdge(
                service_name=name,
                namespace=svc_ns,
                selector=selector,
                ports=tuple(ports_list),
                ready_endpoints=ready_cnt,
                not_ready_endpoints=not_ready_cnt,
            )
        )
    return edges


async def resolve_host_nix_files(
    deps: DiagnosisDeps, 
    host: str,
    *,
    source_branch: str = "main",
) -> list[str]:
    """Return NixOS config path for a given host from Git using the MCP tool"""
    paths: list[str] = []
    try:
        inv_res = await call_tool(
            deps.git_mcp,
            "read_file",
            {"branch": source_branch, "path": "infra/inventory.json"},
        )
        inv_data = json.loads(_extract_text(inv_res))
        hosts = inv_data.get("hosts") if isinstance(inv_data, dict) else []
        for entry in hosts or []:
            if isinstance(entry, dict) and entry.get("name") == host:
                role = str(entry.get("role") or "")
                paths.extend(_ROLE_NIX_MODULES.get(role, ()))
                break
    except Exception as exc:
        log.debug("inventory lookup skipped for %s: %s", host, exc)
    
    paths.append(f"infra/nixos/hosts/{host}/default.nix")
    return paths


async def _fetch_k8s_list(
    deps: DiagnosisDeps,
    kind: str,
    namespace: str,
    warnings: list[str],
) -> str:
    try:
        res = await call_tool(
            deps.kubectl_mcp,
            "get_resource_yaml",
            {"kind": kind, "namespace": namespace, "name": ""},
        )
        return _extract_text(res)
    except Exception as exc:
        warnings.append(f"kubectl list {kind} in {namespace} failed: {exc}")
        return ""


async def _fetch_pod_edges(
    deps: DiagnosisDeps,
    namespace: str,
    warnings: list[str],
) -> list[PodNodeEdge]:
    try:
        pods_res = await call_tool(
            deps.kubectl_mcp,
            "get_pods",
            {"namespace": namespace},
        )
        pod_rows = parse_get_pods_table(_extract_text(pods_res))
    except Exception as exc:
        warnings.append(f"kubectl get_pods in {namespace} failed: {exc}")
        return []

    edges: list[PodNodeEdge] = []
    for pod_name, phase, ready in pod_rows[:_POD_MAX_DESCRIBE]:
        try:
            desc_res = await call_tool(
                deps.kubectl_mcp,
                "describe_pod",
                {"namespace": namespace, "name": pod_name},
            )
            edge = parse_describe_pod(
                _extract_text(desc_res), namespace, fallback_name=pod_name
            )
            if edge is not None:
                edges.append(edge)
                continue
        except Exception as exc:
            warnings.append(
                f"kubectl describe_pod {namespace}/{pod_name} failed: {exc}"
            )
        edges.append(
            PodNodeEdge(
                pod_name=pod_name,
                namespace=namespace,
                node_name="",
                owner_kind="",
                owner_name="",
                phase=phase,
                ready=ready,
            )
        )
    return edges



async def build_cluster_topology(
    deps: DiagnosisDeps,
    namespace: str,
    *,
    source_branch: str = "main",
    extra_hosts: Sequence[str] = (),
) -> ClusterTopologySnapshot:
    """Build a deterministic Pod/Service/Node/OS snapshot for a namespace"""
    warnings: list[str] = []
    
    pods = await _fetch_pod_edges(deps, namespace, warnings)
    svc_yaml = await _fetch_k8s_list(deps, "Service", namespace, warnings)
    services = parse_service_target_edges(
        svc_yaml, "", namespace, warnings=warnings
    )

    node_set = {pod.node_name for pod in pods if pod.node_name}
    node_set.update(host for host in extra_hosts if host)
    if not node_set:
        try:
            nodes_res = await call_tool(deps.kubectl_mcp, "get_nodes", {})
            node_set.update(parse_get_nodes_table(_extract_text(nodes_res)))
        except Exception as exc:
            warnings.append(f"kubectl get_nodes failed: {exc}")
    nodes = tuple(sorted(node_set))

    drifts: list[SysctlDriftItem] = []
    for host in nodes:
        declared_by_key: dict[str, tuple[str, str]] = {}
        for nix_path in await resolve_host_nix_files(
            deps, host, source_branch=source_branch
        ):
            try:
                nix_res = await call_tool(
                    deps.git_mcp,
                    "read_file",
                    {"branch": source_branch, "path": nix_path},
                )
                for key, val in parse_declared_sysctls(_extract_text(nix_res)).items():
                    declared_by_key[key] = (val, nix_path)
            except Exception as exc:
                warnings.append(f"git read_file {nix_path} failed: {exc}")

        for key, (declared_val, source_file) in sorted(declared_by_key.items()):
            try:
                live_res = await call_tool(
                    deps.nixos_mcp,
                    "get_sysctl",
                    {"host": host, "key": key},
                )
                live_val = normalize_sysctl_value(_extract_text(live_res))
            except Exception as exc:
                warnings.append(f"nixos get_sysctl {host}/{key} failed: {exc}")
                continue
            if live_val != declared_val:
                drifts.append(
                    SysctlDriftItem(
                        host=host,
                        key=key,
                        declared=declared_val,
                        live=live_val,
                        source_file=source_file,
                    )
                )

    return ClusterTopologySnapshot(
        namespace=namespace,
        pods=tuple(pods),
        services=tuple(services),
        nodes=nodes,
        sysctl_drifts=tuple(drifts),
        warnings=tuple(warnings),
    )
    

def format_topology_summary(
    snapshot: ClusterTopologySnapshot,
    *,
    max_chars: int = 2000,
) -> str:
    """Render a compact, token-bounded text view of the snapshot for prompts"""
    lines: list[str] = [
        f"Namespace: {snapshot.namespace} | "
        f"Nodes: {', '.join(snapshot.nodes) or 'none'}",
    ]

    lines.append("Pods -> Nodes:")
    if snapshot.pods:
        for pod in snapshot.pods:
            owner = f"{pod.owner_kind}/{pod.owner_name}" if pod.owner_name else "none"
            wait = f" waiting={pod.waiting_reason}" if pod.waiting_reason else ""
            node = pod.node_name or "unscheduled"
            lines.append(
                f" - {pod.pod_name} -> {node} [{owner}] "
                f"phase={pod.phase} ready={pod.ready}{wait}"
            )
    else:
        lines.append(" - none")

    lines.append("Services:")
    if snapshot.services:
        for svc in snapshot.services:
            ports = ",".join(svc.ports) or "none"
            sel = ",".join(
                f"{key}={value}" for key, value in sorted(svc.selector.items())
            )
            lines.append(f" - {svc.service_name} ports=[{ports}] selector={{{sel}}}")
    else:
        lines.append(" - none")

    lines.append("OS Sysctl Drift (live vs declared Git):")
    if snapshot.sysctl_drifts:
        for drift in snapshot.sysctl_drifts:
            lines.append(
                f' - DRIFT {drift.host} {drift.key}: live="{drift.live}" '
                f'declared="{drift.declared}" ({drift.source_file})'
            )
    else:
        lines.append(" - none detected")

    if snapshot.warnings:
        lines.append(f"Warnings ({len(snapshot.warnings)}):")
        for warn in snapshot.warnings[:5]:
            lines.append(f" - {warn}")

    text = "\n".join(lines)
    if len(text) <= max_chars:
        return text
    suffix = "\n...(truncated)"
    cut = max(0, max_chars - len(suffix))
    return text[:cut] + suffix


def _pod_workload_base(pod_name: str) -> str:
    """Strip ReplicaSet/Pod or StatefulSet suffixes to get workload name"""
    name = _POD_RS_SUFFIX_RE.sub("", pod_name.strip())
    return _POD_ORDINAL_SUFFIX_RE.sub("", name)


def parse_configmap_consumers(
    deployment_list_yaml: str,
    configmap_name: str,
) -> tuple[str, ...]:
    """Return sorted deployments referencing a ConfigMap"""
    if not configmap_name:
        return ()
    consumers: set[str] = set()
    for depl in _load_yaml_items(deployment_list_yaml, "Deployment"):
        depl_name = str((depl.get("metadata") or {}).get("name") or "")
        if not depl_name:
            continue
        pod_spec = ((depl.get("spec") or {}).get("template") or {}).get("spec") or {}

        for vol in pod_spec.get("volumes") or []:
            if not isinstance(vol, dict):
                continue
            if (vol.get("configMap") or {}).get("name") == configmap_name:
                consumers.add(depl_name)
            for src in (vol.get("projected") or {}).get("sources") or []:
                if (
                    isinstance(src, dict)
                    and (src.get("configMap") or {}).get("name") == configmap_name
                ):
                    consumers.add(depl_name)

        containers = list(pod_spec.get("containers") or []) + list(
            pod_spec.get("initContainers") or []
        )
        for container in containers:
            if not isinstance(container, dict):
                continue
            for env_from in container.get("envFrom") or []:
                if (
                    isinstance(env_from, dict)
                    and (env_from.get("configMapRef") or {}).get("name")
                    == configmap_name
                ):
                    consumers.add(depl_name)
            for env in container.get("env") or []:
                if not isinstance(env, dict):
                    continue
                cm_ref = (env.get("valueFrom") or {}).get("configMapKeyRef") or {}
                if cm_ref.get("name") == configmap_name:
                    consumers.add(depl_name)
    return tuple(sorted(consumers))


def parse_service_consumers(
    deployment_list_yaml: str,
    service_name: str,
    service_selector: Mapping[str, str] | None = None,
) -> tuple[str, ...]:
    """Return Deployments backing/referencing a Service"""
    if not service_name:
        return ()
    svc_ref_re = re.compile(
        rf"(?:^|://|[@,;\s]){re.escape(service_name)}(?:[:/.@\s,]|$)"
    )
    consumers: set[str] = set()
    for depl in _load_yaml_items(deployment_list_yaml, "Deployment"):
        depl_name = str((depl.get("metadata") or {}).get("name") or "")
        if not depl_name:
            continue
        template = (depl.get("spec") or {}).get("template") or {}
        labels = (template.get("metadata") or {}).get("labels") or {}
        if service_selector and all(
            str(labels.get(key)) == str(value) 
            for key, value in service_selector.items()
        ):
            consumers.add(depl_name)

        pod_spec = template.get("spec") or {}
        containers = list(pod_spec.get("containers") or []) + list(
            pod_spec.get("initContainers") or []
        )
        for container in containers:
            if not isinstance(container, dict):
                continue
            for env in container.get("env") or []:
                if isinstance(env, dict) and svc_ref_re.search(
                    str(env.get("value") or "")
                ):
                    consumers.add(depl_name)
    return tuple(sorted(consumers))


async def resolve_consumer_workloads(
    kubectl_mcp,
    namespace: str,
    target_kind: str,
    target_name: str,
    *,
    topology: ClusterTopologySnapshot | None = None,
) -> tuple[str, ...]:
    """Query namespace for Deployments that use a ConfigMap/Service"""
    if target_kind not in {"ConfigMap", "Service"} or not target_name:
        return ()
    try:
        res = await call_tool(
            kubectl_mcp,
            "get_resource_yaml",
            {"kind": "Deployment", "namespace": namespace, "name": ""},
        )
        depl_yaml = _extract_text(res)
    except Exception as exc:
        log.debug(
            "consumer Deployment scan skipped for %s/%s: %s", 
            target_kind, target_name, exc
        )
        return ()

    if target_kind == "ConfigMap":
        return parse_configmap_consumers(depl_yaml, target_name)

    selector: Mapping[str, str] | None = None
    if topology is not None:
        for svc in topology.services:
            if svc.service_name == target_name and svc.namespace == namespace:
                selector = svc.selector
                break
    return parse_service_consumers(depl_yaml, target_name, selector)


def hosts_for_workloads(
    topology: ClusterTopologySnapshot | None,
    workload_names: Sequence[str],
) -> tuple[str, ...]:
    """Return nodes hosting a given workload (Fallback: all known nodes)"""
    if topology is None:
        return ()
    targets = {name.strip() for name in workload_names if name and name.strip()}
    if not targets:
        return()
    hosts = {
        pod.node_name
        for pod in topology.pods
        if pod.node_name
        and (
            pod.owner_name in targets
            or _pod_workload_base(pod.pod_name) in targets
        )
    }
    if hosts:
        return tuple(sorted(hosts))
    return topology.nodes