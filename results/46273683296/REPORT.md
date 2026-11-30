# Eval Campaign Aggregation Report

Total runs: 171 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 171 | 0.22 | 146.12 | 6.02 | 0.22 (4/18) | 0.06 | 0.11 | 0.84 | 83204.36/1923.34 | 12.08 | 3.26 |

## Per-Scenario Summary

46/171 runs passed, 87 agent-failed, 32 infra-error, 0 gate-uncertain, 6 awaiting-review, 0 not-run
4/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 4/4 | OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 143 ± 3 | — | 7 | 10 |
| k8s-3g-noise | 4/4 | OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 148 ± 8 | — | 7 | 10 |
| k8s-3g-stepped | 3/4 | OK ?? OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 146 ± 4 | — | 6 | 9 |
| k8s-4g | 4/4 | OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 144 ± 2 | — | 7 | 11 |
| k8s-5g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 0/9 | KO KO ESC ?? ESC KO KO ?? ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 2/3 | 4 | 16 |
| k8s-pair-1 | 0/5 | ESC ESC ESC ESC ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | 4/5 | OK OK ?? OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 147 ± 6 | — | 7 | 13 |
| k8s-pair-1-stepped | 3/10 | OK ?? KO ?? KO ESC ESC ?? OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 154 ± 9 | — | 5 | 15 |
| k8s-pair-samefile-1 | 4/4 | OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 148 ± 8 | — | 7 | 11 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 0/18 | ESC ESC ?? ESC ?? ESC ?? ESC ESC ESC ESC ?? KO ESC ESC ESC ?? KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 0/5 | 3 | 21 |
| os-drift-sysctl-stepped | 0/7 | ESC ESC ?? ?? ?? ?? ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 2/5 | 2 | 22 |
| os-portrange-1 | 0/5 | ESC KO ESC KO KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 0/5 | 5 | 19 |
| os-stale-generation | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 3/5 | ?? OK ESC OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 142 ± 2 | — | 6 | 14 |
| cross-pair-1-noise | 2/10 | ?? ESC ESC ESC OK ESC ESC OK ESC ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 142 ± 2 | — | 2 | 19 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-4g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| k8s-pair-samefile-1 | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| k8s-3g-noise | k8s | — | N/A |
| k8s-pair-1-noise | k8s | — | N/A |
| k8s-3g-stepped | k8s | — | N/A |
| k8s-pair-1-stepped | k8s | — | N/A |
| os-drift-sysctl | os | 0/5 | 0.00 |
| cross-pair-1 | cross | — | N/A |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1-noise | cross | — | N/A |
| os-drift-sysctl-stepped | os | 2/5 | 0.40 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| cross-pair-1-noise | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-3g | 4 | 1.00 | 1.00 | 0.00 | 151.53/163.87 | 0.00 |
| k8s-3g-noise | 4 | 1.00 | 1.00 | 0.00 | 169.53/183.86 | 0.00 |
| k8s-3g-stepped | 4 | 1.00 | 1.00 | 0.00 | 157.27/366.32 | 0.00 |
| k8s-4g | 4 | 1.00 | 1.00 | 0.00 | 261.56/272.97 | 0.00 |
| k8s-cascade-1 | 4 | 1.00 | 1.00 | 0.00 | 2007.80/3384.04 | 0.00 |
| k8s-pair-1 | 4 | 0.38 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1-noise | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1-stepped | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-samefile-1 | 4 | 0.25 | 0.25 | 0.00 | 226.79/226.79 | 0.00 |
| os-drift-sysctl | 5 | 0.20 | 0.20 | 0.00 | 1436.39/1436.39 | 0.00 |
| os-drift-sysctl-stepped | 5 | 0.40 | 0.40 | 0.00 | 199.65/983.49 | 0.00 |
| os-portrange-1 | 5 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 59 | 68.89 | 69.33 |
| detect_s | 59 | 9.44 | 15.00 |
| diagnosis_s | 55 | 8.74 | 74.02 |
| remediation_s | 59 | 11.04 | 53.10 |
| gate_s | 23 | 0.00 | 0.00 |
| reconcile_s | 23 | 0.00 | 0.00 |
| watchdog_s | 59 | 124.99 | 1295.96 |
| active_run_s | 59 | 147.19 | 1899.98 |
| lock_wait_s | 59 | 0.00 | 1696.00 |
| total_s | 59 | 199.65 | 2007.80 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 83 (unscored excluded: 0) · Judge attribution rate: 0.53 · Rule-vs-Judge agreement: 0.98 (kappa=0.95, n=83).

---

_Note: std values computed from 77 seeds per cell; treat as directional only._
