---
status: Accepted
date: 2026-12-28
decision-makers: [Adrian Rossa]
consulted: []
informed: []
---

# ADR-0013: Multiple Hypothesis Diagnosis and Deterministic Evidence & Risk Gating (RQ1, RQ3)

## Context and Problem Statement

In the unmodified baseline (`baseline-2026-11-29`), three reasoning and routing
weaknesses persisted even after cross-layer topology (ADR-0010), parallel DLM
orchestration (ADR-0011), and cause-scoped Watchdog timers (ADR-0012):

1. **Greedy single-layer diagnosis and single-defect stopping:** Because `root_cause`
   was the first field of `DiagnosisReport`, the LLM frequently committed to a
   Kubernetes manifest edit on OS-layer faults (`os-portrange-1`, `os-drift-sysctl` —
   deleting the healthy `mem-load` sidecar at `0.78–0.87` confidence) and stopped at
   the first defect in same-file multi-fault manifests (`k8s-pair-samefile-1`, 1/5).
2. **Invalid `patch_body` PRs wasting CI time:** Four baseline runs reached
   `gate_failed` (median reported confidence `0.90`) due to malformed YAML, runtime
   metadata leaked from `live_yaml`, or no-op edits.
3. **Uncalibrated flat confidence threshold (`0.70`):** `_confidence_tier()` trusted
   the LLM's self-reported float uniformly across all actions—escalating valid
   reversible `nixos_rebuild` runs (`0.62`, backed by the `180 s` Dead Man's Switch)
   while auto-merging high-risk wrong-layer K8s edits at `0.85`.

## Decision Drivers

- Preserve single-pass Diagnosis latency and token cost (no extra critic LLM calls)
- Zero test-set leakage: no threshold or weight fitted to the 14-scenario benchmark
- Prevent guaranteed `gate_failed` PRs while allowing self-correction of structural
  YAML typos during diagnosis
- Keep all gating rules general SRE principles (no scenario-specific regexes or
  arbitrary float penalties)
- Preserve backward compatibility with existing `DiagnosisReport` tests and prompt
  injection fencing (`_FENCED_REPORT_FIELDS`)

## Considered Options

1. **Keep raw `_confidence_tier(report)` and single-cause `DiagnosisReport`** —
   leaves `os-portrange-1` sidecar deletions, `gate_failed` PRs, and `k8s-pair-samefile-1`
   single-defect stopping unaddressed.
2. **Multi-agent Critic / ensemble confidence voting** — adds 2×–3× diagnosis latency
   and token cost per run, hurting RQ2 MTTR and RQ3 token budget.
3. **Empirical confidence calibration (Platt/isotonic scaling on baseline runs)** —
   risks test-set data leakage across the 14-scenario evaluation matrix; statistical
   calibration analysis (ECE, Brier score, gate precision/recall) belongs in offline
   Chapter 6 evaluation, not runtime routing.
4. **Heuristic numeric penalty (`-0.30`)** — arbitrary magic constant applied to an
   uncalibrated LLM float; fails to block `0.95` hallucinations while risking false
   escalations on `0.50` runs.
5. **Multi Hypothesis `DiagnosisReport` + structural `ModelRetry` + deterministic
   evidence & risk gating (Chosen)** — structured chain-of-thought in the existing
   single pass plus zero-cost boolean tier routing in `orchestrator/confidence.py`.

## Decision Outcome

Chosen option: **Option 5**, implemented across four files:

1. **Hypothesis-first `DiagnosisReport`** (`agents/diagnosis/src/diagnosis/models.py`,
   `agents/diagnosis/src/diagnosis/agent.py`,
   `agents/remediation/src/remediation/agent.py`):
   - Added `Hypothesis(layer, component, supporting_evidence, refuting_evidence, verified_by_tool)`
     and placed `hypotheses` **before** `root_cause` in `DiagnosisReport` (with
     `default_factory=list` for Python backward compatibility, `required` + `minItems: 1`
     in JSON schema via `json_schema_extra`, and runtime enforcement in
     `_validate_diagnosis_report`).
   - Added `additional_faults_addressed: list[str]` and updated `_SYSTEM_PROMPT` with
     three rules: topology-first inspection, competing K8s + OS/upstream hypotheses
     when `diff` is empty (forbidding unverified sidecar removal), and an all-fields
     manifest audit for same-file multi-faults.
   - Added `hypotheses` and `additional_faults_addressed` to `_FENCED_REPORT_FIELDS`
     in `remediation/agent.py` to maintain prompt-injection fencing.
2. **Split structural retry vs. fail-closed patch validation**
   (`agents/diagnosis/src/diagnosis/models.py`, `agents/diagnosis/src/diagnosis/agent.py`,
   `agents/orchestrator/src/orchestrator/confidence.py`):
   - Shared `find_patch_structure_errors()` validates K8s YAML syntax, mapping shape,
     absence of live runtime keys (`status`, `uid`, `resourceVersion`, `managedFields`,
     `selfLink`), and K8s identity (`apiVersion`/`kind`/`metadata.name`, exempting
     `kind: Kustomization`). Structural errors trigger `ModelRetry` (`retries=2`) inside
     `_validate_diagnosis_report` so formatting slips self-correct in-loop.
   - Context-dependent checks (`patch_no_op_identical_to_declared` and
     `patch_dropped_declared_resource`, scoped strictly to same-file edits so cross-file
     `ConfigMap`/`Service` fixes pass) run **only** in `validate_patch_body()` and fail
     closed to `escalate`—never prompting the LLM to invent bogus edits.
3. **Deterministic evidence & risk gating** (`agents/orchestrator/src/orchestrator/confidence.py`,
   wired into `agents/orchestrator/src/orchestrator/agent.py`):
   - Replaced `_confidence_tier()` with `evaluate_confidence_gate()` returning
     `ConfidenceDecision(tier, raw_confidence, auto_threshold, review_threshold, reasons)`.
   - **Blast-radius thresholds:** `0.60` for reversible live-drift recovery
     (`flux_reconcile`, `nixos_rebuild`), `0.70` for single-workload `git_commit_k8s`,
     `0.80` for `git_commit_nix` or shared `ConfigMap`/`Service` (`len(consumers) > 1`),
     with `0.40` as the Git-action human-review floor.
   - **Three general SRE boolean rules:**
     - **Rule A (Verified OS drift rescue):** Promotes `0.40 <= raw < 0.60`
       `nixos_rebuild` to `auto` when `topology.sysctl_drifts` matches `target_host`
       or an OS read tool (`get_sysctl`, `get_systemd_status`, `get_journal`,
       `get_generations`) probed `target_host`.
     - **Rule B (Container deletion guard):** Caps `git_commit_k8s` at `review` if
       `patch_body` deletes a declared container not implicated in `live_pod_status`.
     - **Rule C (Unaddressed host OS drift guard):** Caps clean-spec same-file
       `git_commit_k8s` at `review` when active `topology.sysctl_drifts` exist on a
       host running the target workload and the report neither verified a
       `k8s`/`config`/`service_dependency` hypothesis nor refuted an `os` hypothesis.

## Consequences

- **Positive:** Zero extra LLM calls or token overhead on valid runs; eliminates
  magic penalty constants and scenario-specific regexes; closes the loop between
  Step 4.1 (`Hypothesis`) and Step 4.2 (`confidence.py`); directly targets
  `os-portrange-1`, `os-drift-sysctl*`, `k8s-pair-samefile-1`, and `gate_failed` PRs.
- **Negative / Trade-offs:** A small amount of extra output tokens per diagnosis for
  the `hypotheses` array (~60–120 tokens); Rules B and C downgrade suspicious runs
  to `review` rather than re-running diagnosis automatically.

## Confirmation

- Unit test suite in `tests/agents/test_confidence.py` verifies schema ordering,
  `ModelRetry` hints, fail-closed patch validation, blast-radius thresholds, and
  Rules A/B/C.
- Live cluster verification via Gate 3 (`exp-m4-rc1`) on
  `os-portrange-1 os-drift-sysctl-stepped k8s-pair-samefile-1 k8s-pair-1 k8s-cascade-1 cross-pair-1-noise`.
- Offline calibration quality (ECE, Brier score, gate precision/recall) will be
  reported in Chapter 6 on the completed `baseline-2027-01-01` vs.
  `treatment-2027-01-01` runs.

## Validation Status

- **Local unit suite:** Verified (`tests/agents/test_confidence.py`, `test_diagnosis.py`, `test_models.py`, `test_untrusted.py`, `test_orchestrator.py`).
- **Live cluster Gate 3 (`exp-m4-rc1`, `results/52336030084`) & RC3 sanity (`exp-m4-rc3`, `results/52550521119`):**
  - `os-portrange-1`, `os-drift-sysctl-stepped`, `k8s-pair-samefile-1` (both faults fixed in 1 PR), `k8s-cascade-1` (`0` rollbacks), and `cross-pair-1-noise` (`2/2` parallel under noise) all passed at `1.00` remediation & `1.00` judge attribution.
  - Confirmed fail-closed gating live in `results/52550521119` (`8d592142`): when Diagnosis hit its tool budget and proposed deleting the healthy `mem-load` sidecar, the gate held the PR at `awaiting_human_review` (`0` rollbacks, `0` destructive repairs).
- **Initial full treatment & controls campaigns (`results/52561108440`, `results/52561402470`):**
  - Treatment thesis (`52561108440`): Judge Composite `0.95`, Attributed Rate `94.0%`, rule-vs-judge `κ = 1.00`.
  - Controls (`52561402470`): Judge Attribution `1.00`; added explicit out-of-band fault escalation guidance to `agents/diagnosis/src/diagnosis/agent.py` so e.g exhausted host disk conditions escalate cleanly instead of triggering `nixos_rebuild` (verified in `results/52951323379`, escalating in `19 s` with zero tool actions).
- **Pre-harness-fix full treatment campaign (`treatment-2026-12-31`, `results/52964402319`):**
  - Passed **62/70 scenarios (88.6%)**, **95/100 faults remediated**, **`0%` collisions**, Judge Attribution **`0.98` (98/100)**, rule-vs-judge **`κ = 1.00`**, median Headline MTTR **`199.0 s`** (3m 19s); scheduled for symmetric rerun alongside `baseline-2027-01-01` after the `harness.py` pre-probe drain fix (`treatment-2027-01-01`).