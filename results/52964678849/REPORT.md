# Eval Campaign Aggregation Report

Total runs: 20 across 1 models and 11 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 20 | 0.35 | 101.39 | 61.06 | 0.70 (7/10) | 0.05 | 0.00 | — | 75399.05/2045.50 | 10.20 | 2.40 |

## Per-Scenario Summary

7/20 runs passed, 13 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 4 not-run
6/11 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | 1/1 | OK — — — — — — — — — | 146 | 1/1 | 7 | 10 |
| k8s-2g | 1/1 | OK — — — — — — — — — | 148 | 1/1 | 7 | 15 |
| k8s-3g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-5g | 1/1 | OK — — — — — — — — — | 146 | 1/1 | 7 | 13 |
| k8s-cascade-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-rollback-1 | 1/1 | OK — — — — — — — — — | 146 | 1/1 | 7 | 17 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 0/1 | ESC — — — — — — — — — | — | 0/1 | 1 | 22 |
| os-1g | 1/10 | OK ESC ESC ESC ESC ESC ESC ESC ESC ESC | 87 | 1/1 | 4 | 29 |
| os-drift-sysctl | no data | — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — — — — | — | — | — | — |
| os-stale-generation | 0/1 | ESC — — — — — — — — — | — | 0/1 | 1 | 16 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — — — — — — | — | — | — | — |
| cross-pair-1-noise | no data | — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | 0/1 | KO — — — — — — — — — | — | 0/1 | 7 | 11 |
| disk-pressure | 1/1 | ESC — — — — — — — — — | 19 | 1/1 | 1 | 16 |
| live-quota-injected | 1/1 | ESC — — — — — — — — — | 16 | 1/1 | 1 | 14 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-1g | k8s | — | N/A |
| k8s-2g | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-5g | k8s | — | N/A |
| k8s-rollback-1 | k8s | — | N/A |
| deceptive-2 | k8s | — | N/A |
| live-quota-injected | k8s | — | N/A |
| os-1 | os | 0/1 | 0.00 |
| os-1g | os | 1/1 | 1.00 |
| os-stale-generation | os | 0/1 | 0.00 |
| disk-pressure | os | 1/1 | 1.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| deceptive-2 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| disk-pressure | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-2g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-5g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-rollback-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| live-quota-injected | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-stale-generation | 1 | — | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 10 | 12.57 | 186.61 |
| detect_s | 10 | 0.92 | 367.43 |
| diagnosis_s | 10 | 11.58 | 371.82 |
| remediation_s | 10 | 8.98 | 369.78 |
| gate_s | 10 | 0.00 | 33.21 |
| reconcile_s | 10 | 0.00 | 96.00 |
| watchdog_s | 10 | 9.71 | 21.00 |
| active_run_s | 10 | 27.25 | 246.45 |
| lock_wait_s | 10 | 0.00 | 2.00 |
| total_s | 10 | 148.00 | 395.00 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 10 (unscored excluded: 0) · Judge attribution rate: 0.90 · Rule-vs-Judge agreement: — (kappa=—, n=0).

---

_Note: std values computed from 10 seeds per cell; treat as directional only._
