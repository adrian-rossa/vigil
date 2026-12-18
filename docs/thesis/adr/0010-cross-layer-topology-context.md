---
status: Accepted
date: 2026-12-17
decision-makers: [Adrian Rossa]
consulted: []
informed: []
---

# ADR-0010: Deterministic Cross-Layer Topology Context (RQ1)

## Context and Problem Statement

In the pinned baseline evaluation run (`baseline-2026-11-29`), unmodified `vigil` failed to isolate
OS-layer faults surfaced through Kubernetes symptom alerts (`os-portrange-1`: 0/5,
`os-drift-sysctl`: 1/5, `cross-pair-1`: 0% `all_remediated`). Four concrete gaps are identified causing
these failures:

1. **Missing cross-layer visibility:** Kubernetes alerts such as `KubePodNotReady` carry
   no `node` label, and `kubectl-mcp`'s `get_pods` omits `spec.nodeName` and container
   waiting reasons. The diagnosis agent saw only K8s YAML (clean `diff`) and
   proposed unrelated and forbidden K8s edits instead of inspecting the worker node.
2. **Role-attached NixOS sysctls invisible:** Worker sysctls (`bridge-nf-call-iptables`,
   `ip_local_port_range`) live in `infra/nixos/modules/k3s/agent.nix`, attached via
   `roleModules` in `infra/nixos/lib/default.nix` rather than `imports` in
   `hosts/<host>/default.nix`.
3. **Multi-token & tab-separated sysctl parsing bugs:** `_declared_sysctl_value` used
   `.split()[-1]` (truncating `"32768 60999"` to `"60999"`), and the watchdog's
   `_parse_sysctl_value` compared Linux's tab-separated `32768\t60999` directly against
   NixOS's space-separated `"32768 60999"`.
4. **Broken K8s-triggered OS recovery lookup:** `_sysctl_recovery_expected` searched
   `diagnosis_context.declared_yaml`, which holds Kubernetes YAML—not NixOS config—when
   an OS fault is triggered by a K8s alert.

## Decision Drivers

- Keep 100% of cross-layer discovery deterministic in Python (outside LLM reasoning)
- Derive OS sysctl checks strictly from Git-declared NixOS configs (zero hardcoded
  benchmark keys)
- Avoid Go MCP server changes or NixOS image rebuilds
- Preserve prompt-injection fencing for all untrusted cluster/OS data

## Considered Options

- #1 Prompt-only changes asking the LLM to manually call `nixos-mcp` on every node
- #2 Rebuild `kubectl-mcp` in Go to add a custom topology RPC
- #3 Build a deterministic Python `ClusterTopologySnapshot` using existing MCP tools
  (`get_resource_yaml` list calls + `read_file` + `get_sysctl`)

## Decision Outcome

**#3.** Add `agents/diagnosis/src/diagnosis/topology.py` and wire it into
`build_diagnosis_context`:

- Fetch `Pod`, `Service`, and `Endpoints` lists in the alert's namespace via
  `kubectl-mcp`'s existing `get_resource_yaml(..., name="")` path to extract
  `Pod -> Node` placement, waiting reasons, and `Service -> Endpoints` readiness.
- Resolve each scheduled node's NixOS files from `infra/inventory.json` (role module
  first, then `hosts/<host>/default.nix`), extract all `boot.kernel.sysctl` keys
  declared in Git, and probe live values via `nixos-mcp`'s `get_sysctl`.
- Normalize sysctl whitespace (`" ".join(v.split())`) across `topology.py`,
  `context.py`, and `watchdog/agent.py`, and look up expected recovery values from
  `diagnosis_context.topology.sysctl_drifts` before falling back to `declared_yaml`.
- Pass a token-bounded, nonce-fenced `topology_summary` into `diagnosis_agent` and
  degrade non-fatally (recording warnings) if any single MCP probe fails.

## Consequences and Known Limitations

- **Positive:** Gives the diagnosis agent and watchdog deterministic Pod -> Service ->
  Node -> OS-sysctl ground truth without benchmark overfitting or Go/Packer rebuilds.
- **Known Limitation (Future Work):** Helm-rendered workloads (`helm.toolkit.fluxcd.io/*`)
  that lack Flux `kustomize.toolkit.fluxcd.io/*` annotations still raise
  `ManifestPathUnresolvable` and are left as future work.