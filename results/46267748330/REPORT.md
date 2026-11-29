# Eval Campaign Aggregation Report

Total runs: 7 across 1 models and 3 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 7 | 0.29 | 141.89 | 0.70 | — | 0.00 | 0.00 | — | 50722.17/898 | 6.83 | 2.50 |

## Per-Scenario Summary

2/7 runs passed, 4 agent-failed, 1 infra-error, 0 gate-uncertain, 0 awaiting-review, 17 not-run
2/3 scenarios passed all seeds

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
| k8s-cascade-1 | no data | — — — — — | — | — | — | — |
| k8s-pair-1 | 1/1 | OK — — — — | 142 | — | 7 | 10 |
| k8s-pair-1-noise | no data | — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — | — | — | — | — |
| os-1g | no data | — — — — — | — | — | — | — |
| os-drift-sysctl | no data | — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — | — | — | — | — |
| os-stale-generation | no data | — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 1/1 | OK — — — — | 141 | — | 7 | 10 |
| cross-pair-1-noise | no data | — — — — — | — | — | — | — |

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
| k8s-pair-1 | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| cross-pair-1 | cross | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 2 | 69.06 | 69.19 |
| detect_s | 2 | 9.87 | 9.87 |
| diagnosis_s | 2 | 4.19 | 4.27 |
| remediation_s | 2 | 10.61 | 10.74 |
| gate_s | 0 | — | — |
| reconcile_s | 0 | — | — |
| watchdog_s | 2 | 123.80 | 124.88 |
| active_run_s | 2 | 141.39 | 142.38 |
| lock_wait_s | 2 | 0.00 | 0.00 |
| total_s | 2 | 167.00 | 176.00 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 4 (unscored excluded: 0) · Judge attribution rate: 0.50 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=4).

---

_Note: std values computed from 5 seeds per cell; treat as directional only._
