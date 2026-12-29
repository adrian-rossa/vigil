# Eval Campaign Aggregation Report

Total runs: 6 across 1 models and 2 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 6 | 0.67 | 130.62 | 62.08 | — | 0.17 | 0.17 | 1.00 | 101508.33/3153.67 | 13.67 | 6 |

## Per-Scenario Summary

5/6 runs passed, 1 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 18 not-run
1/2 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — | — | — | — | — |
| k8s-2g | no data | — — — — | — | — | — | — |
| k8s-3g | no data | — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — | — | — | — | — |
| k8s-4g | no data | — — — — | — | — | — | — |
| k8s-5g | no data | — — — — | — | — | — | — |
| k8s-cascade-1 | no data | — — — — | — | — | — | — |
| k8s-pair-1 | 2/4 | OK KO OK ?? | 157 ± 7 | — | 6 | 15 |
| k8s-pair-1-noise | no data | — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — | — | — | — | — |
| os-1g | no data | — — — — | — | — | — | — |
| os-drift-sysctl | no data | — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — | — | — | — | — |
| os-stale-generation | no data | — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — | — | — | — | — |
| cross-pair-1-noise | 2/2 | OK OK — — | 105 ± 94 | — | 6 | 11 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — | — | — | — | — |
| disk-pressure | no data | — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-pair-1 | k8s | — | N/A |
| cross-pair-1-noise | cross | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1-noise | 1 | 1.00 | 1.00 | 0.00 | 205.31/205.31 | 0.00 |
| k8s-pair-1 | 1 | 1.00 | 1.00 | 0.00 | 424.38/424.38 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 2 | 69.01 | 69.14 |
| detect_s | 2 | 10.20 | 11.20 |
| diagnosis_s | 2 | 22.47 | 71.50 |
| remediation_s | 2 | 16.72 | 49.26 |
| gate_s | 2 | 33.54 | 75.26 |
| reconcile_s | 2 | 95.00 | 192.00 |
| watchdog_s | 2 | 24.11 | 590.77 |
| active_run_s | 2 | 209.19 | 1184.29 |
| lock_wait_s | 2 | 31.00 | 795.00 |
| total_s | 2 | 205.31 | 424.38 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 4 (unscored excluded: 0) · Judge attribution rate: 1.00 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=4).

---

_Note: std values computed from 4 seeds per cell; treat as directional only._
