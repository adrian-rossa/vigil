# Eval Campaign Aggregation Report

Total runs: 4 across 1 models and 2 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 4 | 0.75 | 109.37 | 66.74 | — | 0.00 | 0.00 | — | 114420.50/3469 | 16 | 4.75 |

## Per-Scenario Summary

3/4 runs passed, 0 agent-failed, 0 infra-error, 0 gate-uncertain, 1 awaiting-review, 20 not-run
1/2 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — | — | — | — | — |
| k8s-2g | no data | — — | — | — | — | — |
| k8s-3g | no data | — — | — | — | — | — |
| k8s-3g-noise | no data | — — | — | — | — | — |
| k8s-3g-stepped | no data | — — | — | — | — | — |
| k8s-4g | no data | — — | — | — | — | — |
| k8s-5g | no data | — — | — | — | — | — |
| k8s-cascade-1 | no data | — — | — | — | — | — |
| k8s-pair-1 | 1/2 | OK ?? | 149 | — | 4 | 20 |
| k8s-pair-1-noise | no data | — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — | — | — | — | — |
| k8s-rollback-1 | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — | — | — | — | — |
| os-1g | no data | — — | — | — | — | — |
| os-drift-sysctl | no data | — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — | — | — | — | — |
| os-portrange-1 | no data | — — | — | — | — | — |
| os-stale-generation | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — | — | — | — | — |
| cross-pair-1-noise | 2/2 | OK OK | 90 ± 81 | — | 6 | 12 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — | — | — | — | — |
| disk-pressure | no data | — — | — | — | — | — |
| live-quota-injected | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-pair-1 | k8s | — | N/A |
| cross-pair-1-noise | cross | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1-noise | 1 | 1.00 | 1.00 | 0.00 | 204.02/204.02 | 0.00 |
| k8s-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 2 | 70.89 | 72.32 |
| detect_s | 2 | 10.64 | 10.64 |
| diagnosis_s | 2 | 14.27 | 23.97 |
| remediation_s | 2 | 14.78 | 17.69 |
| gate_s | 2 | 18.58 | 18.60 |
| reconcile_s | 2 | 96.00 | 96.00 |
| watchdog_s | 2 | 10.00 | 19.46 |
| active_run_s | 2 | 179.40 | 183.64 |
| lock_wait_s | 2 | 0.00 | 30.00 |
| total_s | 2 | 204.00 | 204.02 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 4 (unscored excluded: 0) · Judge attribution rate: 0.75 · Rule-vs-Judge agreement: 0.75 (kappa=0.00, n=4).

---

_Note: std values computed from 2 seeds per cell; treat as directional only._
