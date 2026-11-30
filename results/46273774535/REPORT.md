# Eval Campaign Aggregation Report

Total runs: 37 across 1 models and 11 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 37 | 0.14 | 98.88 | 66.17 | 0.50 (4/8) | 0.00 | 0.00 | — | 57492.15/1143.85 | 8.59 | 1.56 |

## Per-Scenario Summary

5/37 runs passed, 19 agent-failed, 12 infra-error, 0 gate-uncertain, 1 awaiting-review, 0 not-run
3/11 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | 1/1 | OK — — — — — — — — — — — — — — — — — — — — — — — | 147 | 1/1 | 7 | 11 |
| k8s-2g | 1/1 | OK — — — — — — — — — — — — — — — — — — — — — — — | 151 | 1/1 | 7 | 15 |
| k8s-3g | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-5g | 1/4 | OK ESC ESC ESC — — — — — — — — — — — — — — — — — — — — | 142 | 1/1 | 7 | 12 |
| k8s-cascade-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| k8s-rollback-1 | 0/1 | ESC — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 1 | 9 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 0/1 | ESC — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 1 | 21 |
| os-1g | 0/1 | ?? — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| os-stale-generation | 0/1 | ?? — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 1 | 24 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| cross-pair-1-noise | no data | — — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | 0/1 | ?? — — — — — — — — — — — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | 0/1 | ?? — — — — — — — — — — — — — — — — — — — — — — — | — | 0/1 | 6 | 27 |
| live-quota-injected | 1/1 | ESC — — — — — — — — — — — — — — — — — — — — — — — | 16 | 1/1 | 1 | 21 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-1g | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-2g | k8s | — | N/A |
| k8s-5g | k8s | — | N/A |
| k8s-rollback-1 | k8s | — | N/A |
| deceptive-2 | k8s | — | N/A |
| live-quota-injected | k8s | — | N/A |
| os-1 | os | 0/1 | 0.00 |
| os-1g | os | — | N/A |
| os-stale-generation | os | 0/1 | 0.00 |
| disk-pressure | os | 0/1 | 0.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| k8s-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-2g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-5g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-rollback-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 4 | 7.04 | 187.00 |
| detect_s | 4 | 0.00 | 0.00 |
| diagnosis_s | 4 | 5.72 | 10.62 |
| remediation_s | 4 | 9.63 | 14.29 |
| gate_s | 2 | 0.00 | 0.00 |
| reconcile_s | 2 | 0.00 | 0.00 |
| watchdog_s | 4 | 125.08 | 125.55 |
| active_run_s | 4 | 145.69 | 150.54 |
| lock_wait_s | 4 | 0.00 | 92.00 |
| total_s | 4 | 142.00 | 243.00 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 4 (unscored excluded: 0) · Judge attribution rate: 0.75 · Rule-vs-Judge agreement: — (kappa=—, n=0).

---

_Note: std values computed from 24 seeds per cell; treat as directional only._
