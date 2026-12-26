# Eval Campaign Aggregation Report

Total runs: 12 across 1 models and 6 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 12 | 0.42 | 137.47 | 50.00 | 1.00 (2/2) | 0.00 | 0.00 | — | 135448.58/2876.33 | 18.42 | 3.75 |

## Per-Scenario Summary

5/12 runs passed, 7 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 12 not-run
1/6 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — | — | — | — | — |
| k8s-2g | no data | — — — | — | — | — | — |
| k8s-3g | no data | — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — | — | — | — | — |
| k8s-4g | no data | — — — | — | — | — | — |
| k8s-5g | no data | — — — | — | — | — | — |
| k8s-cascade-1 | 1/2 | OK ESC — | 177 | 1/1 | 4 | 31 |
| k8s-pair-1 | 1/1 | OK — — | 149 | — | 7 | 10 |
| k8s-pair-1-noise | 1/2 | OK ESC — | 148 | — | 4 | 16 |
| k8s-pair-1-stepped | no data | — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — | — | — | — | — |
| os-1g | no data | — — — | — | — | — | — |
| os-drift-sysctl | 1/2 | OK ?? — | 51 | 1/1 | 6 | 34 |
| os-drift-sysctl-stepped | no data | — — — | — | — | — | — |
| os-portrange-1 | no data | — — — | — | — | — | — |
| os-stale-generation | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 1/2 | ?? OK — | 163 | — | 5 | 13 |
| cross-pair-1-noise | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — | — | — | — | — |
| disk-pressure | no data | — — — | — | — | — | — |
| live-quota-injected | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-pair-1 | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-pair-1-noise | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| cross-pair-1 | cross | — | N/A |
| os-drift-sysctl | os | 1/1 | 1.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-cascade-1 | 1 | 1.00 | 1.00 | 0.00 | 329.72/329.72 | 0.00 |
| k8s-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| k8s-pair-1-noise | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| os-drift-sysctl | 1 | 1.00 | 1.00 | 0.00 | 184.87/184.87 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 5 | 68.41 | 68.73 |
| detect_s | 5 | 10.24 | 11.24 |
| diagnosis_s | 5 | 19.31 | 36.00 |
| remediation_s | 5 | 12.92 | 19.57 |
| gate_s | 5 | 33.81 | 52.36 |
| reconcile_s | 5 | 95.00 | 95.00 |
| watchdog_s | 5 | 129.26 | 191.00 |
| active_run_s | 5 | 364.93 | 428.56 |
| lock_wait_s | 5 | 14.00 | 55.00 |
| total_s | 5 | 300.00 | 329.72 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 8 (unscored excluded: 0) · Judge attribution rate: 1.00 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=8).

---

_Note: std values computed from 3 seeds per cell; treat as directional only._
