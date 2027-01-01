---
status: Accepted
date: 2026-12-21
decision-makers: [Adrian Rossa]
consulted: []
informed: []
---

# ADR-0011: Parallel Multi-Fault Orchestration, Deterministic Lock Manager, and Active Incident Registry (RQ2, RQ3)

## Context and Problem Statement

In the pinned baseline (`baseline-2026-11-29`), unmodified `vigil` serialized its entire
remediation pipeline behind a single process-wide lock (`_RUN_LOCK`) and dropped new
polled alerts whenever `active_run_count() > 0`. Four failure modes followed directly:

1. **Severe queue latency on concurrent faults:** Independent faults in different files
   or layers (`k8s-pair-1`, `cross-pair-1`, `k8s-cascade-1`) queued behind one another.
2. **Alert storms and unlabelled noise crashes:** Repeated alerts across pod hashes
   spawned redundant queued runs, while k3s scrape-target alerts (`KubeSchedulerDown`,
   `KubeProxyDown`, `KubeControllerManagerDown`) lacked resource labels and crashed
   immediately with `ResourceKindUnresolvable`.
3. **Unsafe parallel Git execution:** `git-mcp` keeps a single session `CloneDir` and
   calls `os.RemoveAll(previous)` on `clone_repo`, so concurrent runs sharing one
   `git-mcp` subprocess would corrupt each other's clones.
4. **Same-file overwrite & single-cause bias:** Removing `_RUN_LOCK` without per-file
   locking and freshness checks risks two runs overwriting each other's manifest edits,
   while single-cause prompt bias caused the model to stop at the first defect in
   multi-defect manifests (`k8s-pair-samefile-1`).

## Decision Drivers

- Keep ingestion routing, locking, and concurrency safety deterministic in
  Python
- Achieve zero configuration collisions on shared manifests and hosts, and zero
  deadlocks when acquiring multiple locks
- Keep Python agent code Kubernetes-distribution-agnostic (no hardcoded k3s silences)
- Work identically for both Alertmanager `POST /webhook` (`PROM_POLLER_ENABLED=false`,
  `repeat_interval: 12h`, per ADR-0005) and Prometheus polling
- Require zero Go MCP server or NixOS Packer image rebuilds

## Considered Options

- #1 Upfront LLM/ML Decision Model to classify independent vs. cascading alerts
- #2 Global worker pool without per-resource locks (relying on GitHub PR merge conflicts)
- #3 Deterministic `ActiveIncidentRegistry` + resource-scoped `DeterministicLockManager`
  (DLM) with Optimistic Concurrency Control (OCC) + per-run `git-mcp` isolation

## Decision Outcome

**#3.**

### 1. Deterministic Lock Manager (`orchestrator/locks.py`) + local Git Clones

- Replace global `_RUN_LOCK` with `DeterministicLockManager` keyed by canonical target
  resources: `git:<normalized_manifest_path>` and `host:<hostname>`.
- Read-only diagnosis runs completely in parallel without holding locks. Disjoint
  manifests and disjoint layers (e.g. a K8s manifest and a NixOS worker host) execute
  remediation and verification concurrently; writes targeting the same manifest or host
  serialize cleanly.
- Multi-key acquisitions always sort keys lexicographically and unwind acquired locks
  on timeout or cancellation, eliminating circular-wait deadlocks.
- **Per-run `git-mcp` sessions (`git_mcp_factory`):** Each concurrent run opens its own
  `MCPServerStdio` `git-mcp` subprocess, giving it an isolated clone directory without
  modifying Go server code.
- **Git Re-clone + Compare-Before-Write:** Each run snapshots DLM write-version counters
  before `clone_repo`. Inside the acquired Git lock, if the run waited (`lease.wait_s > 0`)
  or the manifest's write-version changed since cloning, it re-clones `source_branch`
  and compares live Git YAML against `diagnosis_context.declared_yaml`. Unchanged files
  proceed at zero extra token cost; changed files trigger one fresh diagnosis on `v1` so
  Run B never overwrites Run A's merged fix.

### 2. Active Incident Registry (`orchestrator/registry.py`)

- **Distribution-agnostic noise filtering:** Built-in ignores contain only universal
  Prometheus meta-alerts (`Watchdog`, `InfoInhibitor`), `status == "resolved"`, and
  advisory `severity == "info"` alerts (automated remediation acts on `warning` and
  `critical` incidents). Cluster-specific exemptions are injected via
  `VIGIL_IGNORED_ALERTS` in `infra/terraform/servers.tf`, supporting both plain alert
  names (e.g. k3s `KubeSchedulerDown`, `KubeControllerManagerDown`, `KubeProxyDown`)
  and generic label-scoped matchers `AlertName:label=value`. After opening TCP port
  `9100` in `infra/nixos/modules/k3s/common.nix` (shared across `baseline-2027-01-01`
  and `treatment-2027-01-01`) resolved `TargetDown:job=node-exporter` at the cluster layer,
  `servers.tf` now silences only the three k3s embedded control-plane scrape alerts
  (`KubeSchedulerDown,KubeControllerManagerDown,KubeProxyDown`).
- **Canonical scope grouping:** Deployment, StatefulSet, DaemonSet, and Pod alerts
  (stripping ReplicaSet/Pod random suffixes via regex) normalize to
  `workload:<namespace>/<name>`; host alerts normalize to `host:<hostname>`.
- **Atomic phase lifecycle (`diagnosing` -> `analyzing` -> `remediating` -> `verifying`):**
  - During `diagnosing` (context collection, before prompt is sent): duplicate alert names 
    are suppressed to avoid prompt bloat; *unseen* alert names attach to the incident.
  - Right before the LLM runs, `drain_attached_and_freeze()` atomically pops attached
    alerts into `FaultEvent.alerts` and transitions the incident to `analyzing` (diagnosis
    after prompt is sent), sealing the mid-diagnosis arrival race.
  - During `analyzing`, `remediating`, or `verifying`: already-seen alert names are
    suppressed; *unseen* related alert names return `decision="defer"` and are queued in
    `deferred_faults`.
- **Event-driven deferred re-dispatch (no cooldown timer):**
  - On the webhook path (`main.py`), `complete()` pops queued `deferred_faults` and
    triggers `on_deferred()` immediately so a late second fault is never lost despite
    Alertmanager's `repeat_interval: 12h`. However, when a `workload:` scope run
    finishes with `outcome == "success"` (Watchdog already verified that exact
    workload healthy for 3 consecutive readings), deferred alerts on that same
    `workload:` scope are skipped instead of replayed; failed/degraded `workload:`
    runs and all `host:` scopes still replay via `on_deferred()`.
  - On the poller path (`poller.py`), the global `active_run_count()` blocker is removed
    and `"defer"` fingerprints are left unmarked so the next poll retries automatically.
  - Post-remediation cooldown timers are deliberately omitted: Watchdog's
    `HEALTHY_STREAK_K = 3` (~15 s) verification streak while active, Alertmanager's 12h
    repeat interval, and the poller's `PROM_HANDLED_TTL_S` already suppress trailing
    alerts without risking delayed or dropped immediate regressions.

### 3. Same-File Multi-Defect Prompting

- `diagnosis/agent.py` is instructed to inspect the full diff, manifest, and all alerts
  in `Fault` and include all independent same-file defects in `patch_body`.
- `remediation/agent.py` is instructed to apply every defect listed in the report within
  its single commit (`GIT_COMMIT_BUDGET = 1`).

## Consequences and Trade-offs

- **Positive:** Eliminates global pipeline queuing across independent faults, prevents
  same-file overwrite collisions via DLM + OCC, deduplicates alert storms deterministically,
  and allows same-file multi-fault scenarios to resolve in a single PR.
- **Trade-off (accepted):** Skipping `on_deferred` replay on `workload:` scopes after
  `outcome == "success"` eliminates redundant symptom runs, while `host:` scopes and
  failed/degraded `workload:` runs still replay one fresh diagnosis pass without
  re-coupling webhook mode to Prometheus `/api/v1/alerts` (preserving ADR-0005,
  synthetic `/webhook` triggers, and immunity to Prometheus's 15–60 s resolution lag).
- **Prerequisite for live multi-fault validation:** Parallel remediation exposes global
  watchdog false rollbacks (when Workload A recovers while Fault B is still active);
  live multi-fault validation (Gate 2) therefore runs immediately after Milestone 3
  (cause-scoped watchdog + adaptive timers / ADR 0012).
- **Gate 2 refinement (`fix/gate2-remediation-and-dlm`):** Two subtle OCC edge cases
  observed in Gate 2 (`results/51972854288`) were tightened: (1) `locks.py` now records
  `wait_s > 0` only when `lock.locked()` was actually `True` before acquiring (avoiding
  microsecond elapsed time tripping stale checks on uncontended locks), and
  (2) `_refresh_if_stale()` only diffs against `diagnosis_context.declared_yaml` when
  `report.manifest_path == diagnosis_context.manifest_path` (otherwise requiring
  `version_changed`), preventing unrelated cross-layer files from being compared.
- **Gate 3 refinement (parallel teardown drain, retry `git-mcp` session, and `info` filter):**
  Gate 3 (`results/52336030084`) surfaced three edge cases fixed before the final
  treatment tag:
  (1) **Parallel teardown drain (`orchestrator/main.py`, `eval/src/eval/harness.py`):**
  When an unrelated or faster run finished before concurrent runs wrote their first
  `*_trace.jsonl`, `_wait_for_drain()` exited early and `between-scenarios.sh` ran
  `systemctl stop` while parallel Watchdogs were still verifying already-merged fixes,
  triggering fail-safe shutdown rollbacks. `GET /healthz` now exposes `active_runs`,
  and `harness.py` drains `active_runs == 0` after `poll_health_probes()` before
  recording `attempt.json` and stopping the service. These shared harness/testbed
  updates (`GET /healthz.active_runs`, `eval/src/eval/harness.py`,
  `eval/src/eval/timings.py`, `between-scenarios.sh` Alertmanager pod reset, and
  `infra/nixos/modules/k3s/common.nix` port `9100`) were subsequently synced onto
  `baseline-2027-01-01` to eliminate baseline/treatment asymmetry.
  (2) **Retry `git-mcp` session (`orchestrator/agent.py`):** `_run_orchestration()`
  now forwards `git_mcp_factory` into queued retry tasks (`try-2`) so retries open a
  fresh `git-mcp` subprocess rather than inheriting try 1's closed session.
  (3) **Advisory severity filter (`orchestrator/registry.py`):** `is_noise_fault()`
  drops alerts whose severity is strictly `"info"` so advisory alerts (e.g.
  `CPUThrottlingHigh`) do not trigger remediation without hardcoding alert names.
  (4) **Label-scoped cluster-profile matchers (`orchestrator/registry.py`,
  `infra/terraform/servers.tf`):** Smoke run `results/52486606740` confirmed that
  Hetzner's intentionally closed worker port `9100` fires `TargetDown`
  (`job=node-exporter`) ~10–12 min after every cluster boot, adding ~9 min, ~386k
  tokens, a false `destructive_repair`, and reduced Judge D3 scope precision.
  `is_noise_fault()` now supports generic `AlertName:label=value` entries in
  `VIGIL_IGNORED_ALERTS`, and `servers.tf` originally added `TargetDown:job=node-exporter`
  so Python remains cluster-agnostic and all other `TargetDown` alerts stay active.
- **Post-campaign refinement (`results/52561108440`, `results/52561402470`):**
  (1) **Workload deferred-replay skip (`orchestrator/agent.py`):** When a `workload:`
  scope run ends with `outcome == "success"`, `run_orchestration()` now skips replaying
  same-scope `deferred_faults` (eliminating redundant `ESC` / duplicate-PR runs on
  `k8s-3g*` and `k8s-cascade-1`), while still replaying on `host:` scopes and on
  failed/degraded `workload:` runs (covered by `tests/agents/test_orchestrator.py`).
  (2) **Shared testbed symmetry (`infra/nixos/modules/k3s/common.nix`,
  `infra/terraform/servers.tf`, `eval/scripts/between-scenarios.sh`):** TCP port
  `9100` is now open on all k3s nodes (removing `TargetDown:job=node-exporter` from
  `VIGIL_IGNORED_ALERTS`), and `between-scenarios.sh` deletes (`--wait=false`) and
  waits via `kubectl rollout status statefulset` for Alertmanager's ephemeral
  `emptyDir` pod between trials (eliminating cross-trial
  `os-drift-sysctl -> cross-pair-1` Alertmanager notification carryover) on both
  `baseline-2027-01-01` and `treatment-2027-01-01`.
  (3) **Pre-probe drain fix (`eval/src/eval/harness.py`):** In cancelled baseline
  campaign `52965019782` (`baseline-2026-12-31`), running `_wait_for_drain()` with
  `active_runs == 0` *before* `poll_health_probes()` caused queued baseline `_RUN_LOCK`
  backlogs to block health-probe polling for up to `600 s` after faults were already
  recovered (e.g., `k8s-3g` fixed at `2m 23s` but probed at `5m 23s`). The pre-probe
  `_wait_for_drain()` call was removed so `poll_health_probes()` measures true service
  recovery immediately once the tracked run finishes, while the post-probe
  `_wait_for_drain()` remains (capped at `_POST_PROBE_DRAIN_TIMEOUT_S = 180 s`) so
  `between-scenarios.sh` still never interrupts an active Watchdog. Applied
  symmetrically across `baseline-2027-01-01` and `treatment-2027-01-01`.