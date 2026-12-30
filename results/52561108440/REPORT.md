# Eval Campaign Aggregation Report

Total runs: 115 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 115 | 0.73 | 146.15 | 98.69 | 1.00 (5/5) | 0.01 | 0.10 | 1.00 | 111710.81/3318.34 | 14.83 | 5.51 |

## Per-Scenario Summary

96/115 runs passed, 18 agent-failed, 0 infra-error, 0 gate-uncertain, 1 awaiting-review, 5 not-run
6/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 5/10 | OK ESC OK ESC OK ESC OK ESC OK ESC — — | 165 ± 11 | — | 4 | 13 |
| k8s-3g-noise | 5/10 | OK ESC OK ESC OK ESC OK ESC OK ESC — — | 159 ± 6 | — | 4 | 15 |
| k8s-3g-stepped | 8/10 | OK OK OK ?? OK OK OK OK OK ESC — — | 159 ± 9 | — | 6 | 14 |
| k8s-4g | 5/5 | OK OK OK OK OK — — — — — — — | 162 ± 2 | — | 7 | 12 |
| k8s-5g | no data | — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 5/7 | OK OK ESC OK ESC OK OK — — — — — | 163 ± 12 | — | 5 | 17 |
| k8s-pair-1 | 8/12 | OK OK KO OK KO OK OK KO OK KO OK OK | 222 ± 168 | — | 7 | 14 |
| k8s-pair-1-noise | 7/12 | KO OK KO OK KO OK OK OK ?? KO OK OK | 262 ± 191 | — | 6 | 17 |
| k8s-pair-1-stepped | 6/10 | KO OK KO OK OK OK OK KO KO OK — — | 166 ± 15 | — | 7 | 16 |
| k8s-pair-samefile-1 | 5/6 | OK OK ESC OK OK OK — — — — — — | 158 ± 10 | — | 6 | 15 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 5/5 | OK OK OK OK OK — — — — — — — | 35 ± 2 | — | 4 | 16 |
| os-drift-sysctl-stepped | 5/5 | OK OK OK OK OK — — — — — — — | 37 ± 4 | — | 4 | 15 |
| os-portrange-1 | 5/5 | OK OK OK OK OK — — — — — — — | 39 ± 3 | 5/5 | 4 | 14 |
| os-stale-generation | no data | — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 5/5 | OK OK OK OK OK — — — — — — — | 161 ± 8 | — | 7 | 11 |
| cross-pair-1-noise | 10/10 | OK OK OK OK OK OK OK OK OK OK — — | 101 ± 67 | — | 6 | 14 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |
| k8s-4g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| k8s-pair-samefile-1 | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| k8s-3g-noise | k8s | — | N/A |
| k8s-pair-1-noise | k8s | — | N/A |
| k8s-3g-stepped | k8s | — | N/A |
| k8s-pair-1-stepped | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| os-drift-sysctl | os | — | N/A |
| cross-pair-1 | cross | — | N/A |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1-noise | cross | — | N/A |
| os-drift-sysctl-stepped | os | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 5 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| cross-pair-1-noise | 5 | 1.00 | 1.00 | 0.00 | 219.51/222.12 | 0.00 |
| k8s-3g | 5 | 1.00 | 1.00 | 0.00 | 219.85/230.86 | 0.00 |
| k8s-3g-noise | 5 | 1.00 | 1.00 | 0.00 | 208.92/229.40 | 0.00 |
| k8s-3g-stepped | 5 | 1.00 | 1.00 | 0.00 | 321.42/358.93 | 0.00 |
| k8s-4g | 5 | 1.00 | 1.00 | 0.00 | 269.40/293.08 | 0.00 |
| k8s-cascade-1 | 5 | 1.00 | 1.00 | 0.00 | 277.99/287.86 | 0.00 |
| k8s-pair-1 | 5 | 0.80 | 0.60 | 0.00 | 615.16/681.86 | 0.00 |
| k8s-pair-1-noise | 5 | 0.60 | 0.20 | 0.00 | 444.46/444.46 | 0.00 |
| k8s-pair-1-stepped | 5 | 0.60 | 0.20 | 0.00 | 318.86/318.86 | 0.00 |
| k8s-pair-samefile-1 | 5 | 0.80 | 0.80 | 0.00 | 188.09/206.89 | 0.00 |
| os-drift-sysctl | 5 | 1.00 | 1.00 | 0.00 | 167.66/173.74 | 0.00 |
| os-drift-sysctl-stepped | 5 | 1.00 | 1.00 | 0.00 | 163.29/175.64 | 0.00 |
| os-portrange-1 | 5 | 1.00 | 1.00 | 0.00 | 233.71/237.70 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 70 | 68.76 | 69.51 |
| detect_s | 70 | 10.77 | 11.24 |
| diagnosis_s | 70 | 15.96 | 29.65 |
| remediation_s | 70 | 9.94 | 26.44 |
| gate_s | 70 | 33.71 | 86.88 |
| reconcile_s | 70 | 95.00 | 287.00 |
| watchdog_s | 70 | 10.53 | 200.00 |
| active_run_s | 70 | 174.15 | 785.91 |
| lock_wait_s | 70 | 0.00 | 480.00 |
| total_s | 70 | 221.89 | 581.47 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 100 (unscored excluded: 0) · Judge attribution rate: 0.94 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=100).

---

_Note: std values computed from 12 seeds per cell; treat as directional only._
