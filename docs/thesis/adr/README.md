# Thesis ADRs

Decision records for this fork's evaluation work. Upstream decisions live in
[`docs/adr/`](../../adr/); this directory holds the choices made *for the this work*, so the two sets
stay separable when the fork is diffed against upstream.

Format follows the upstream ADRs: `status`, `date`, `decision-makers`, then Context, Decision
Drivers, Considered Options, Decision Outcome, Consequences, Confirmation, and Pros and Cons per
option. Every record states a **Validation Status**, because most of these were taken by reading code
and have not yet been exercised against the cluster.

## Index

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-measurement-base-and-ref-selection.md) | Base is upstream `v1.1.0` (`576184a8`); measured state is `series_ref` + annotated tag (`baseline-2026-11-29`) | Confirmed |
| [0002](0002-testbed-runtime-ownership.md) | `vigil`'s harness owns the runtime; SREGym contributes rubric/fault patterns only | Confirmed |
| [0003](0003-multi-fault-scenario-contract.md) | Additive `faults:` list, reusable `faults.py` injector, per-fault `health_probe` and `severity` | Confirmed |
| [0004](0004-application-under-test.md) | `vigil-app` + `app-backend` + `internal-worker` (`astronomy-shop` deferred) | Confirmed |
| [0005](0005-fault-detection-path.md) | Real `PrometheusRule`s (`for: 1m`, `group_by: ['...']`), synthetic fallback, poller off | Confirmed |
| [0006](0006-traffic-and-grading.md) | Stepped traffic on `vigil-app` (Locust deferred); probes for state, rules for mechanics, pinned judge (`kimi-k3.1-pro:cloud`) for semantics | Confirmed (κ pending) |
| [0007](0007-noise-and-fault-selection.md) | Noise factor (`pod_delete` + `cpu_stress`) on SREGym schedule without Chaos Mesh; 2 OS sysctl faults + `internal-worker` | Confirmed |
| [0008](0008-zero-change-baseline.md) | Zero-change `vigil` baseline (trace-derived RCA, no `RunRecord` patch); teardown by branch reset + orchestrator stop/start | Confirmed |
| [0009](0009-latency-instrumentation.md) | Derive all timings in `eval/timings.py` from `*_trace.jsonl` and git; `gate_s`/`reconcile_s` null when no PR merges | Confirmed |
| [0010](0010-cross-layer-topology-context.md) | Deterministic `ClusterTopologySnapshot` (`Pod -> Service -> Node -> OS sysctl`), multi-token/tab sysctl fix, and K8s-triggered OS recovery lookup (Helm deferred) | Confirmed |
| [0011](0011-parallel-orchestration-dlm-registry.md) | Replace `_RUN_LOCK` with resource-scoped DLM + OCC freshness re-check, per-run `git-mcp` sessions, and deterministic `ActiveIncidentRegistry` (deferred webhook replay, no cooldown) | Confirmed (Gate 2) |
| [0012](0012-cause-scoped-watchdog-and-adaptive-timers.md) | Cause-scoped `consumer_workloads` Watchdog, two-phase adaptive timers (`120 s` OS / `180 s` workload / `420 s` ConfigMap), bounded host-repair deferral, and `gate_ended_at`/`reconcile_ready_at` timestamps | Confirmed (Gate 2) |
| [0013](0013-evidence-grounded-confidence-gate.md) | Hypothesis-first `DiagnosisReport`, structural `ModelRetry` vs. fail-closed patch validation, and deterministic evidence & risk gating (`0.60`/`0.70`/`0.80` + Rules A/B/C) | Confirmed (Gate 3) |

## How the decisions depend on each other

```mermaid
flowchart LR
  A1["0001<br/>measured ref"]
  A2["0002<br/>runtime owner"]
  A3["0003<br/>scenario contract"]
  A4["0004<br/>application"]
  A5["0005<br/>detection path"]
  A6["0006<br/>traffic + grading"]
  A7["0007<br/>noise + faults"]
  A8["0008<br/>baseline"]
  A9["0009<br/>timers"]

  A2 -->|"implies"| A8
  A2 -->|"needs"| A4
  A2 -->|"allows"| A7
  A3 -->|"carries detection:"| A5
  A3 -->|"carries workload:"| A6
  A3 -->|"carries health_probe:"| A6
  A3 -->|"carries noise:"| A7
  A3 -->|"carries severity:"| A7
  A4 -->|"supplies load and traces"| A6
  A4 -->|"supplies the eviction victim"| A7
  A5 -->|"supplies detect_s"| A9
  A5 -->|"records which alert was consumed"| A7
  A6 -->|"reads RunRecord.root_cause"| A8
  A7 -->|"selects the matrix"| A8
  A9 -->|"supplies run_gaps_s"| A8
  A1 -->|"defines the ref teardown returns to"| A8
```
## Conventions

- One decision per record. Where a record has two headings under Decision Outcome, they were taken
  together and appear as one index entry
- Cite file paths, not symbols alone, so a reader can find the code
- Record what was rejected and why; a decision without alternatives is a preference
- `Validation Status` is honest: "Not started" is normal here
- ADR numbers are stable. A merged record takes the slot its subject already occupied in the
  reading order, and old numbers are recorded above and never reused
