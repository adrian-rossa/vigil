# Eval Campaign Aggregation Report

Total runs: 137 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 137 | 0.17 | 145.24 | 7.67 | 0.17 (1/6) | 0.02 | 0.13 | 1.00 | 56319.22/1376.16 | 7.76 | 2.62 |

## Per-Scenario Summary

38/137 runs passed, 91 agent-failed, 6 infra-error, 0 gate-uncertain, 2 awaiting-review, 0 not-run
1/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 3/5 | OK OK ESC OK ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 147 ± 9 | — | 5 | 11 |
| k8s-3g-noise | 5/8 | ESC OK OK ESC OK OK ESC OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 143 ± 4 | — | 5 | 13 |
| k8s-3g-stepped | 2/10 | ESC ESC ?? ESC ESC ESC OK ESC ESC OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 142 ± 3 | — | 5 | 14 |
| k8s-4g | 2/2 | OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 142 ± 1 | — | 7 | 12 |
| k8s-5g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 0/6 | KO KO KO ESC ?? KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 6 | 16 |
| k8s-pair-1 | 2/8 | OK KO ?? ESC ESC ESC OK KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 149 ± 10 | — | 7 | 13 |
| k8s-pair-1-noise | 2/14 | OK KO ESC ESC ESC ESC OK KO KO ?? KO KO KO KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 140 ± 0 | 1/2 | 6 | 14 |
| k8s-pair-1-stepped | 1/3 | OK KO KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 141 | — | 7 | 17 |
| k8s-pair-samefile-1 | 2/3 | OK ESC OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 143 ± 1 | — | 5 | 11 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 0/5 | ESC ESC ESC ESC ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | 1 | 19 |
| os-drift-sysctl-stepped | 0/1 | ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | 1 | 21 |
| os-portrange-1 | 0/10 | KO ?? ESC ESC ESC ESC TO ESC ESC ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 3 | 12 |
| os-stale-generation | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 1/6 | ESC ESC OK ?? KO ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 138 | 0/2 | 3 | 18 |
| cross-pair-1-noise | 1/7 | ESC ESC ESC ESC ESC ESC OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 155 | — | 2 | 19 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |
| k8s-4g | k8s | — | N/A |
| k8s-1 | None | — | N/A |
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
| cross-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| cross-pair-1-noise | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-3g | 2 | 1.00 | 1.00 | 0.00 | 165.96/322.92 | 0.00 |
| k8s-3g-noise | 2 | 1.00 | 1.00 | 0.00 | 280.89/1040.91 | 1.00 |
| k8s-3g-stepped | 1 | 1.00 | 1.00 | 0.00 | 991.05/991.05 | 0.00 |
| k8s-4g | 2 | 1.00 | 1.00 | 0.00 | 239.42/245.47 | 0.00 |
| k8s-cascade-1 | 2 | 1.00 | 1.00 | 0.00 | 1520.21/2939.34 | 0.00 |
| k8s-pair-1 | 2 | 1.00 | 1.00 | 0.00 | 220.05/1058.36 | 0.00 |
| k8s-pair-1-noise | 2 | 0.75 | 0.50 | 0.00 | 794.95/794.95 | 1.00 |
| k8s-pair-1-stepped | 1 | 1.00 | 1.00 | 0.00 | 777.29/777.29 | 0.00 |
| k8s-pair-samefile-1 | 2 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |
| os-drift-sysctl | 1 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |
| os-drift-sysctl-stepped | 1 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |
| os-portrange-1 | 1 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 21 | 68.57 | 68.83 |
| detect_s | 21 | 9.99 | 262.93 |
| diagnosis_s | 21 | 29.32 | 89.12 |
| remediation_s | 21 | 19.82 | 51.53 |
| gate_s | 13 | 0.00 | 0.00 |
| reconcile_s | 13 | 0.00 | 0.00 |
| watchdog_s | 21 | 639.27 | 1929.87 |
| active_run_s | 21 | 796.41 | 2814.88 |
| lock_wait_s | 21 | 603.00 | 2349.00 |
| total_s | 21 | 777.29 | 2939.34 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 30 (unscored excluded: 0) · Judge attribution rate: 0.70 · Rule-vs-Judge agreement: 0.93 (kappa=0.83, n=30).

---

_Note: std values computed from 49 seeds per cell; treat as directional only._
