# Eval Campaign Aggregation Report

Total runs: 19 across 1 models and 10 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 19 | 0.37 | 151.11 | 12.89 | 1.00 (1/1) | 0.00 | 0.05 | 1.00 | 49681.08/1774.33 | 7.92 | 4.75 |

## Per-Scenario Summary

8/19 runs passed, 4 agent-failed, 7 infra-error, 0 gate-uncertain, 0 awaiting-review, 5 not-run
7/10 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — | — | — | — | — |
| k8s-3g | 1/1 | OK — — — — — — | 180 | — | 7 | 10 |
| k8s-3g-noise | 1/1 | OK — — — — — — | 149 | — | 7 | 9 |
| k8s-3g-stepped | 1/1 | OK — — — — — — | 146 | — | 7 | 10 |
| k8s-4g | 1/1 | OK — — — — — — | 143 | — | 7 | 10 |
| k8s-5g | no data | — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 0/2 | KO ESC — — — — — | — | 1/1 | 4 | 13 |
| k8s-pair-1 | 0/3 | ESC ESC ESC — — — — | — | — | — | — |
| k8s-pair-1-noise | 1/1 | OK — — — — — — | 144 | — | 7 | 10 |
| k8s-pair-1-stepped | 1/1 | OK — — — — — — | 145 | — | 7 | 10 |
| k8s-pair-samefile-1 | 1/1 | OK — — — — — — | 151 | — | 7 | 10 |
| k8s-rollback-1 | no data | — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — | — | — | — | — |
| os-drift-sysctl | no data | — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — | — | — | — | — |
| os-stale-generation | no data | — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — — — | — | — | — | — |
| cross-pair-1-noise | no data | — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — | — | — | — | — |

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

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| k8s-3g | 1 | 1.00 | 1.00 | 0.00 | 197.81/197.81 | 0.00 |
| k8s-3g-noise | 1 | 1.00 | 1.00 | 0.00 | 183.47/183.47 | 0.00 |
| k8s-3g-stepped | 1 | 1.00 | 1.00 | 0.00 | 181.32/181.32 | 0.00 |
| k8s-4g | 1 | 1.00 | 1.00 | 0.00 | 267.40/267.40 | 0.00 |
| k8s-cascade-1 | 1 | 1.00 | 1.00 | 0.00 | 2497.05/2497.05 | 0.00 |
| k8s-pair-1 | 1 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1-noise | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1-stepped | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-samefile-1 | 1 | 0.00 | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 9 | 69.31 | 69.73 |
| detect_s | 9 | 9.16 | 9.46 |
| diagnosis_s | 8 | 6.27 | 70.30 |
| remediation_s | 9 | 11.93 | 55.96 |
| gate_s | 2 | 0.00 | 0.00 |
| reconcile_s | 2 | 0.00 | 0.00 |
| watchdog_s | 9 | 125.05 | 1602.55 |
| active_run_s | 9 | 145.76 | 2364.85 |
| lock_wait_s | 9 | 0.00 | 1899.00 |
| total_s | 9 | 197.81 | 2497.05 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 13 (unscored excluded: 0) · Judge attribution rate: 0.62 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=13).

---

_Note: std values computed from 7 seeds per cell; treat as directional only._
