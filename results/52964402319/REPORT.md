# Eval Campaign Aggregation Report

Total runs: 116 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 116 | 0.76 | 129.70 | 77.76 | 0.86 (6/7) | 0.04 | 0.06 | 0.71 | 111001.31/3297.14 | 14.48 | 5.54 |

## Per-Scenario Summary

93/116 runs passed, 19 agent-failed, 2 infra-error, 0 gate-uncertain, 2 awaiting-review, 4 not-run
7/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 5/5 | OK OK OK OK OK — — — — — — — — | 153 ± 8 | — | 7 | 11 |
| k8s-3g-noise | 5/7 | ESC OK OK ?? OK OK OK — — — — — — | 155 ± 10 | — | 6 | 14 |
| k8s-3g-stepped | 5/5 | OK OK OK OK OK — — — — — — — — | 150 ± 6 | — | 7 | 12 |
| k8s-4g | 5/5 | OK OK OK OK OK — — — — — — — — | 149 ± 6 | — | 7 | 12 |
| k8s-5g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 5/8 | TO ESC OK OK OK OK ESC OK — — — — — | 149 ± 2 | 1/2 | 5 | 18 |
| k8s-pair-1 | 9/10 | OK OK OK OK OK OK KO OK OK OK — — — | 219 ± 157 | — | 7 | 15 |
| k8s-pair-1-noise | 9/12 | KO ?? KO OK OK OK OK OK OK OK OK OK — | 160 ± 8 | — | 7 | 14 |
| k8s-pair-1-stepped | 7/10 | OK KO OK OK OK ?? KO OK OK OK — — — | 162 ± 11 | — | 6 | 17 |
| k8s-pair-samefile-1 | 5/5 | OK OK OK OK OK — — — — — — — — | 148 ± 2 | — | 7 | 12 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 5/5 | OK OK OK OK OK — — — — — — — — | 33 ± 1 | — | 4 | 17 |
| os-drift-sysctl-stepped | 5/5 | OK OK OK OK OK — — — — — — — — | 33 ± 4 | — | 4 | 16 |
| os-portrange-1 | 5/5 | OK OK OK OK OK — — — — — — — — | 30 ± 2 | 5/5 | 4 | 13 |
| os-stale-generation | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 9/10 | OK OK OK OK OK OK ?? OK OK OK — — — | 102 ± 64 | — | 5 | 15 |
| cross-pair-1-noise | 9/11 | OK OK OK TO OK OK OK OK OK OK ESC — — | 105 ± 69 | — | 5 | 13 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-1 | None | — | N/A |
| k8s-3g | k8s | — | N/A |
| k8s-4g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| k8s-pair-samefile-1 | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| k8s-3g-noise | k8s | — | N/A |
| k8s-pair-1-noise | k8s | — | N/A |
| k8s-3g-stepped | k8s | — | N/A |
| k8s-pair-1-stepped | k8s | — | N/A |
| os-drift-sysctl | os | — | N/A |
| cross-pair-1 | cross | — | N/A |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1-noise | cross | — | N/A |
| os-drift-sysctl-stepped | os | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 5 | 0.90 | 0.80 | 0.00 | 180.91/229.25 | 0.00 |
| cross-pair-1-noise | 5 | 0.90 | 0.80 | 0.00 | 198.71/238.34 | 0.20 |
| k8s-3g | 5 | 1.00 | 1.00 | 0.00 | 171.69/203.74 | 0.00 |
| k8s-3g-noise | 5 | 1.00 | 1.00 | 0.00 | 165.96/797.59 | 0.00 |
| k8s-3g-stepped | 5 | 1.00 | 1.00 | 0.00 | 175.37/177.43 | 0.00 |
| k8s-4g | 5 | 1.00 | 1.00 | 0.00 | 262.32/269.06 | 0.00 |
| k8s-cascade-1 | 5 | 1.00 | 1.00 | 0.00 | 347.69/359.76 | 0.00 |
| k8s-pair-1 | 5 | 0.90 | 0.80 | 0.00 | 220.88/700.05 | 0.00 |
| k8s-pair-1-noise | 5 | 0.90 | 0.80 | 0.00 | 212.56/238.25 | 0.00 |
| k8s-pair-1-stepped | 5 | 0.70 | 0.40 | 0.00 | 206.22/222.13 | 0.00 |
| k8s-pair-samefile-1 | 5 | 1.00 | 1.00 | 0.00 | 162.01/176.47 | 0.00 |
| os-drift-sysctl | 5 | 1.00 | 1.00 | 0.00 | 154.92/161.39 | 0.00 |
| os-drift-sysctl-stepped | 5 | 1.00 | 1.00 | 0.00 | 148.86/163.79 | 0.00 |
| os-portrange-1 | 5 | 1.00 | 1.00 | 0.00 | 223.27/225.33 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 70 | 68.71 | 69.28 |
| detect_s | 70 | 10.54 | 11.52 |
| diagnosis_s | 70 | 11.99 | 28.91 |
| remediation_s | 70 | 9.38 | 20.21 |
| gate_s | 70 | 18.88 | 53.29 |
| reconcile_s | 70 | 95.00 | 206.00 |
| watchdog_s | 70 | 10.51 | 131.00 |
| active_run_s | 70 | 151.96 | 483.13 |
| lock_wait_s | 70 | 0.00 | 90.00 |
| total_s | 70 | 199.00 | 359.76 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 100 (unscored excluded: 0) · Judge attribution rate: 0.98 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=100).

---

_Note: std values computed from 13 seeds per cell; treat as directional only._
