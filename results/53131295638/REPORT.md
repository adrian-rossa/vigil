# Eval Campaign Aggregation Report

Total runs: 3 across 1 models and 2 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 3 | 0.67 | 182.88 | 21.01 | — | 0.00 | 0.00 | — | 67509/2339 | 9.33 | 5 |

## Per-Scenario Summary

2/3 runs passed, 1 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 21 not-run
1/2 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — | — | — | — | — |
| k8s-2g | no data | — — | — | — | — | — |
| k8s-3g | 1/2 | OK ESC | 198 | — | 4 | 10 |
| k8s-3g-noise | no data | — — | — | — | — | — |
| k8s-3g-stepped | no data | — — | — | — | — | — |
| k8s-4g | no data | — — | — | — | — | — |
| k8s-5g | no data | — — | — | — | — | — |
| k8s-cascade-1 | no data | — — | — | — | — | — |
| k8s-pair-1 | 1/1 | OK — | 168 | — | 7 | 9 |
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
| cross-pair-1-noise | no data | — — | — | — | — | — |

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
| k8s-3g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| k8s-3g | 1 | 1.00 | 1.00 | 0.00 | 240.33/240.33 | 0.00 |
| k8s-pair-1 | 1 | 1.00 | 1.00 | 0.00 | 314.51/314.51 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 2 | 68.61 | 68.64 |
| detect_s | 2 | 9.10 | 9.40 |
| diagnosis_s | 2 | 13.58 | 82.79 |
| remediation_s | 2 | 27.13 | 42.23 |
| gate_s | 1 | 0.00 | 0.00 |
| reconcile_s | 1 | 0.00 | 0.00 |
| watchdog_s | 2 | 123.75 | 123.96 |
| active_run_s | 2 | 168.02 | 254.90 |
| lock_wait_s | 2 | 0.00 | 198.00 |
| total_s | 2 | 240.33 | 314.51 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 3 (unscored excluded: 0) · Judge attribution rate: 0.67 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=3).

---

_Note: std values computed from 2 seeds per cell; treat as directional only._
