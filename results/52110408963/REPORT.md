# Eval Campaign Aggregation Report

Total runs: 174 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 174 | 0.27 | 148.89 | 8.71 | 0.18 (2/11) | 0.05 | 0.17 | 1.00 | 84405.47/2113.52 | 12.03 | 3.89 |

## Per-Scenario Summary

62/174 runs passed, 64 agent-failed, 43 infra-error, 0 gate-uncertain, 5 awaiting-review, 0 not-run
4/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 s78 s79 s80 s81 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 5/5 | OK OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 151 ± 15 | — | 7 | 11 |
| k8s-3g-noise | 5/5 | OK OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 148 ± 9 | — | 7 | 10 |
| k8s-3g-stepped | 5/5 | OK OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 151 ± 9 | — | 7 | 10 |
| k8s-4g | 4/5 | SE OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 145 ± 8 | — | 7 | 11 |
| k8s-5g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 0/5 | KO KO KO KO KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | 7 | 17 |
| k8s-pair-1 | 1/10 | ESC ESC ESC ESC ESC ESC ESC ESC ESC OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 141 | — | 7 | 10 |
| k8s-pair-1-noise | 5/5 | OK OK OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 149 ± 9 | — | 7 | 10 |
| k8s-pair-1-stepped | 4/8 | OK OK KO KO KO KO OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 144 ± 8 | — | 7 | 12 |
| k8s-pair-samefile-1 | 6/8 | OK OK OK OK OK OK ESC ?? — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 147 ± 7 | 0/2 | 6 | 12 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 s78 s79 s80 s81 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 0/17 | ?? KO KO KO ESC ESC ESC ESC ?? ESC ESC ESC ESC ESC ESC ?? KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | 3 | 22 |
| os-drift-sysctl-stepped | 0/5 | ?? ?? ESC ?? ESC — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 1/4 | 2 | 23 |
| os-portrange-1 | 0/5 | KO KO ?? KO KO — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | 1/5 | 6 | 21 |
| os-stale-generation | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 s78 s79 s80 s81 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 3/5 | ?? TO OK OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 153 ± 11 | — | 6 | 8 |
| cross-pair-1-noise | 2/5 | ?? ESC ESC OK OK — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | 148 ± 10 | — | 4 | 17 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35 s36 s37 s38 s39 s40 s41 s42 s43 s44 s45 s46 s47 s48 s49 s50 s51 s52 s53 s54 s55 s56 s57 s58 s59 s60 s61 s62 s63 s64 s65 s66 s67 s68 s69 s70 s71 s72 s73 s74 s75 s76 s77 s78 s79 s80 s81 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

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
| os-drift-sysctl | os | — | N/A |
| cross-pair-1 | cross | — | N/A |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1-noise | cross | — | N/A |
| os-drift-sysctl-stepped | os | 1/4 | 0.25 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| cross-pair-1-noise | 4 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-3g | 5 | 1.00 | 1.00 | 0.00 | 174.53/200.32 | 0.00 |
| k8s-3g-noise | 5 | 1.00 | 1.00 | 0.00 | 151.82/187.96 | 0.00 |
| k8s-3g-stepped | 5 | 1.00 | 1.00 | 0.00 | 176.17/194.04 | 0.00 |
| k8s-4g | 4 | 1.00 | 1.00 | 0.00 | 248.62/291.25 | 0.00 |
| k8s-cascade-1 | 5 | 1.00 | 1.00 | 0.00 | 2499.61/2582.87 | 0.00 |
| k8s-pair-1 | 5 | 1.00 | 1.00 | 0.00 | 254.43/278.77 | 0.00 |
| k8s-pair-1-noise | 5 | 1.00 | 1.00 | 0.00 | 261.54/380.69 | 0.00 |
| k8s-pair-1-stepped | 5 | 0.90 | 0.80 | 0.00 | 235.92/274.83 | 0.00 |
| k8s-pair-samefile-1 | 5 | 0.20 | 0.20 | 0.00 | 1149.64/1149.64 | 0.00 |
| os-drift-sysctl | 5 | 0.20 | 0.20 | 0.00 | 1031.78/1031.78 | 0.00 |
| os-drift-sysctl-stepped | 5 | 0.20 | 0.20 | 0.00 | 1040.69/1040.69 | 0.00 |
| os-portrange-1 | 5 | 0.40 | 0.40 | 0.00 | 549.87/623.00 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 67 | 68.69 | 70.63 |
| detect_s | 67 | 9.60 | 10.05 |
| diagnosis_s | 63 | 6.26 | 46.12 |
| remediation_s | 67 | 8.91 | 46.40 |
| gate_s | 16 | 0.00 | 0.00 |
| reconcile_s | 16 | 0.00 | 0.00 |
| watchdog_s | 67 | 138.25 | 1627.49 |
| active_run_s | 66 | 153.41 | 2369.99 |
| lock_wait_s | 67 | 0.00 | 1907.00 |
| total_s | 67 | 245.39 | 2499.61 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 95 (unscored excluded: 0) · Judge attribution rate: 0.52 · Rule-vs-Judge agreement: 0.97 (kappa=0.94, n=95).

---

_Note: std values computed from 81 seeds per cell; treat as directional only._
