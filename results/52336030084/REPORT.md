# Eval Campaign Aggregation Report

Total runs: 12 across 1 models and 7 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 12 | 0.50 | 101.01 | 73.30 | 1.00 (1/1) | 0.17 | 0.17 | 0.50 | 95836.22/2913.11 | 13.44 | 4.22 |

## Per-Scenario Summary

6/12 runs passed, 2 agent-failed, 3 infra-error, 0 gate-uncertain, 1 awaiting-review, 12 not-run
5/7 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — | — | — | — | — |
| k8s-3g | no data | — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — | — | — | — | — |
| k8s-5g | no data | — — — — — | — | — | — | — |
| k8s-cascade-1 | 1/1 | OK — — — — | 169 | — | 7 | 13 |
| k8s-pair-1 | 0/1 | ?? — — — — | — | — | 1 | 26 |
| k8s-pair-1-noise | no data | — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | 1/1 | OK — — — — | 166 | — | 7 | 10 |
| k8s-rollback-1 | no data | — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — | — | — | — | — |
| os-1g | no data | — — — — — | — | — | — | — |
| os-drift-sysctl | no data | — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | 1/1 | OK — — — — | 37 | — | 4 | 11 |
| os-portrange-1 | 1/1 | OK — — — — | 31 | 1/1 | 4 | 10 |
| os-stale-generation | no data | — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — | — | — | — | — |
| cross-pair-1-noise | 2/2 | OK OK — — — | 101 ± 94 | — | 6 | 14 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| os-portrange-1 | cross | — | N/A |
| os-drift-sysctl-stepped | os | — | N/A |
| k8s-pair-samefile-1 | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| cross-pair-1-noise | cross | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1-noise | 1 | 1.00 | 1.00 | 0.00 | 205.21/205.21 | 0.00 |
| k8s-cascade-1 | 1 | 1.00 | 1.00 | 0.00 | 288.27/288.27 | 0.00 |
| k8s-pair-1 | 1 | 1.00 | 1.00 | 0.00 | 134.86/134.86 | 0.00 |
| k8s-pair-samefile-1 | 1 | 1.00 | 1.00 | 0.00 | 182.75/182.75 | 0.00 |
| os-drift-sysctl-stepped | 1 | 1.00 | 1.00 | 0.00 | 160.86/160.86 | 0.00 |
| os-portrange-1 | 1 | 1.00 | 1.00 | 0.00 | 225.31/225.31 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 6 | 68.87 | 68.99 |
| detect_s | 6 | 11.08 | 11.18 |
| diagnosis_s | 6 | 10.98 | 23.51 |
| remediation_s | 6 | 10.85 | 16.57 |
| gate_s | 5 | 33.40 | 34.86 |
| reconcile_s | 5 | 95.00 | 96.00 |
| watchdog_s | 6 | 10.00 | 19.43 |
| active_run_s | 6 | 42.53 | 202.73 |
| lock_wait_s | 6 | 0.00 | 30.00 |
| total_s | 6 | 182.75 | 288.27 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 9 (unscored excluded: 0) · Judge attribution rate: 0.78 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=9).

---

_Note: std values computed from 5 seeds per cell; treat as directional only._
