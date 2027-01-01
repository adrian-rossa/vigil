---
status: Accepted
date: 2026-12-26
decision-makers: [Adrian Rossa]
consulted: []
informed: []
---

# ADR-0012: Cause-Scoped Watchdog, Two-Phase Adaptive Timers, and Phase Timestamps (RQ2, RQ3)

## Context and Problem Statement

In the pinned baseline (`baseline-2026-11-29`), the deterministic Watchdog
(`agents/watchdog/src/watchdog/agent.py`) caused three empirical failure modes once
multi-fault and cascading scenarios were introduced:

1. **Whole-namespace rollback thrashing on non-workload fixes:** For non-`Deployment`
   targets (`ConfigMap` in `k8s-cascade-1`, `Service` in `k8s-pair-1`), Watchdog fell
   back to checking `ready_pods == total_pods` across the entire namespace. Any
   unrelated unhealthy pod in the same namespace could trigger a false rollback.
2. **Rigid single-phase `300 s` window misaligned with both Kubernetes and NixOS:**
   - On `k8s-cascade-1`, `300 s` included Flux sync time (~30 s) *plus* kubelet
     ConfigMap volume sync (~60–90 s) *plus* `CrashLoopBackOff` backoff (up to 300 s),
     causing **23 false rollbacks** and a `p50` MTTR of `2,497 s` (41.6 min).
   - On NixOS (`nixos_rebuild`), `WATCHDOG_WINDOW_S = 300 s` and
     `ROLLBACK_VERIFY_WINDOW_S = 180 s` met or exceeded `rollback-gate.timer`'s
     `OnActiveSec=180s` (`reboot-force`), letting the Dead Man's Switch reboot the
     node before Watchdog timed out cleanly.
3. **Cross-layer false rollbacks & coarse RQ2 latency attribution:** Under parallel
   execution (ADR-0011), a K8s workload hosted on a node actively undergoing
   `nixos_rebuild` (`cross-pair-1`) could fail readiness probes temporarily due to host
   networking drift rather than a bad K8s patch. In addition, `eval/timings.py` left
   `reconcile_s` and 43/68 `gate_s` values `null`, lumping CI gate and Flux sync time
   into `watchdog_s`.

## Decision Drivers

- Keep Watchdog 100% deterministic (zero LLM calls, zero mutation tools)
- Require zero RBAC changes (`eval-runner-clusterrole.yaml` does not grant `endpoints`)
- Eliminate false rollbacks on `k8s-cascade-1` and concurrent pairs (`k8s-pair-1`,
  `cross-pair-1`) without weakening genuine rollback detection (`k8s-rollback-1`)
- Keep all OS verification deadlines strictly below the 180 s NixOS Dead Man's Switch
- Preserve full backward compatibility with baseline `RunRecord` fixtures and tests

## Considered Options

- #1 Raise global `WATCHDOG_WINDOW_S` to `600 s` and probe `Endpoints` for Services
- #2 Add an LLM judge inside Watchdog to decide whether a rollback is warranted
- #3 Deterministic consumer-workload scoping, two-phase reconcile-anchored adaptive
  timers, bounded host-repair deferral, and explicit `RunRecord` phase timestamps

## Decision Outcome

**#3.**

### 1. Cause-Scoped Consumer Workloads (`diagnosis/topology.py`, `watchdog/agent.py`)

- For `ConfigMap` and `Service` targets, Orchestrator deterministically discovers
  consumer Deployments via already-permitted `get_resource_yaml(kind="Deployment")`
  (`parse_configmap_consumers` for `volumes`/`projected`/`envFrom`/`env.valueFrom`;
  `parse_service_consumers` for Service `selector` matches and container `env`
  references) unioned with the triggering alert's workload label.
- Watchdog verifies `rollout_status` for **only** those `consumer_workloads`,
  ignoring unrelated broken pods in the same namespace.
- `Endpoints` probing was rejected because `eval-runner-clusterrole.yaml` omits
  `endpoints` (least privilege) and `Endpoints/app-backend` remains populated even
  when `targetPort: 8080` breaks `vigil-app`'s `/healthz` probe.

### 2. Two-Phase Event-Anchored Adaptive Timers (`watchdog/agent.py`, `orchestrator/agent.py`)

- **Phase A (`RECONCILE_TIMEOUT_S = 120 s`):** For actions with `expected_revision`,
  Watchdog waits until Flux reports the merged revision cleanly (`flux_ready != False`),
  records `reconcile_ready_at`, and fast-fails with `reason="reconcile_timeout"` if
  Flux never converges. Stale `ProgressDeadlineExceeded` conditions from an old
  Deployment generation (`observedGeneration != generation`) no longer false-abort
  fixes before Kubernetes observes the new spec.
- **Phase B (Target-Adaptive Convergence Window, starting *after* Phase A):**
  - OS (`nixos_rebuild`): `OS_WATCHDOG_WINDOW_S = 120 s` plus an Orchestrator stage
    cap `OS_STAGE_SAFETY_WINDOW_S = 150 s` — strictly below NixOS's 180 s
    `rollback-gate.timer`.
  - `Deployment` / `StatefulSet` / `Service`: `WORKLOAD_WATCHDOG_WINDOW_S = 180 s`.
  - `ConfigMap`: `CONFIGMAP_WATCHDOG_WINDOW_S = 420 s` to accommodate kubelet volume
    sync (~60–90 s) + `CrashLoopBackOff` exponential backoff (up to 300 s).

### 3. Bounded Host-Repair Deferral (`watchdog/agent.py`, `orchestrator/agent.py`)

- Orchestrator passes `target_hosts` (from `hosts_for_workloads`, falling back to
  known cluster nodes for unscheduled `Pending` pods) and a read-only DLM callback
  (`is_host_repair_active`) into `WatchdogDeps`.
- During Phase B, if a K8s target is unhealthy while a hosting node holds an active
  `host:<node>` lock, Watchdog pauses its convergence deadline up to
  `HOST_DEFER_MAX_S = 180 s`, preventing cross-layer false rollbacks without risking
  unbounded hangs or coupling `watchdog` to `orchestrator`.

### 4. Exact Phase Timestamps for RQ2 (`orchestrator/models.py`, `eval/timings.py`)

- Added optional `gate_ended_at` and `reconcile_ready_at` UTC ISO fields to
  `RunRecord` (default `None`).
- `eval/src/eval/timings.py` prefers these fields when present to compute `gate_s`,
  `reconcile_s`, and `watchdog_s` cleanly for 100% of treatment runs, while falling
  back to the ADR-0009 git-commit/trace derivation for baseline records.

## Consequences and Trade-offs

- **Positive:** Eliminates `k8s-cascade-1` rollback thrashing, isolates multi-fault
  verification in shared namespaces, protects cross-layer runs from false rollbacks,
  keeps OS verification safely inside the 180 s Dead Man's Switch, and cleanly splits
  CI gate vs. Flux sync vs. Watchdog latency for RQ2.
- **Trade-off (accepted):** Genuine bad `ConfigMap` patches now wait up to `420 s`
  post-sync before rolling back (acceptable because ConfigMap recovery in Kubernetes
  is fundamentally bounded by kubelet sync + CrashLoopBackOff).

## Validation Status

- **Local unit suite:** Verified (`test_watchdog.py`, `test_topology.py`,
  `test_orchestrator.py`, `test_nixos_staging.py`, `test_timings.py`).
- **Live cluster — Gate 2 (`exp-m3-parallel-watchdog`, `results/51972854288`):**
  - `k8s-cascade-1`: **100%** remediated, **0 rollbacks** (vs. 23 in baseline), Headline
    MTTR **41.6 min → 5m 30s** (7.6× faster).
  - `os-drift-sysctl`: **100%** remediated, Headline MTTR **3m 05s** (vs. 8m 16s in M1).
  - `k8s-pair-1`, `k8s-pair-1-noise`, `cross-pair-1`: parallel execution with **0
    collisions**, judge `attributed_rate: 1.00 (8/8)`, `relationship_correct_rate: 1.00
    (4/4)`, `kappa: 1.00`, and cleanly split phase timings (`gate_s`, `reconcile_s`,
    `watchdog_s`). Remediation stopped at 1/2 faults per pair due to two blockers now
    fixed: `Service` omitted from `infra/policy/remediation.rego` (shared fix in
    `baseline-2026-12-27`) and the `nixos_rebuild` prompt failing to instruct
    re-staging the current generation (`N == current`, even gen `1`) on `live_only_drift`
    (fixed in `agents/remediation/src/remediation/agent.py`, `fix/gate2-remediation-and-dlm`).
- **Parallel GitOps revision superseding fix (`results/52486606740`):** When two
  parallel K8s PRs on `k8s-pair-1` merged 6 s apart (`5035a1cf` then `1448528a`),
  Flux synced directly to the newer descendant commit `1448528a` (which already
  contains `5035a1cf`). Strict SHA equality in `revision_matches()` caused Run 1 to
  hit `reconcile_timeout` at `120 s` and roll back its own applied fix.
  `orchestrator/agent.py` now records merged SHAs in merge order per branch
  (`_MERGED_REVISIONS`) and passes an `is_revision_applied` callback on
  `WatchdogDeps` so `_wait_for_reconcile()` accepts either an exact match or any
  later merged revision on the same branch (`flux_idx >= exp_idx`). The full 5-seed
  campaign (`results/52561108440`) then revealed that Phase B
  (`is_workload_healthy()`) still called strict `revision_matches()`, causing 14
  false rollbacks across `k8s-pair-1*` after Phase A had accepted a superseding
  parallel commit. `is_workload_healthy()` now accepts the optional
  `is_revision_applied` callback (passed from `run_watchdog()` via
  `deps.is_revision_applied`), covered by
  `test_is_workload_healthy_accepts_superseded_parallel_revision` in
  `tests/agents/test_watchdog.py`, while all replica and condition convergence checks
  remain strict.
- **Controls campaign OS generation refinement (`results/52561402470`):**
  `agents/remediation/src/remediation/agent.py` now distinguishes broken current
  NixOS generations (rolling back to `N = current - 1`, fixing `os-1` and
  `os-stale-generation`) from runtime parameter drift while the current generation is
  valid (re-staging `N = current`, preserving `os-drift-sysctl*` and `os-portrange-1`).
  Verified live in sanity campaign `results/52951323379` (7/7 scenarios passed, `0`
  rollbacks on `k8s-pair-1`, `stage_generation(1)` rollback on `os-1` and
  `os-stale-generation`, and `stage_generation(1)` re-stage on `os-drift-sysctl` and
  `cross-pair-1`).