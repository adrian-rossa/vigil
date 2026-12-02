# Eval Campaign Aggregation Report

Total runs: 15 across 1 models and 6 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 15 | 0.20 | 45.18 | 32.19 | 1.00 (4/4) | 0.00 | 0.00 | — | 58550.60/1105.73 | 8.80 | 1 |

## Per-Scenario Summary

3/15 runs passed, 11 agent-failed, 1 infra-error, 0 gate-uncertain, 0 awaiting-review, 9 not-run
3/6 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-3g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-5g | no data | — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — — — — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 0/1 | ESC — — — — — — — — — | — | 1/1 | 1 | 22 |
| os-1g | 1/1 | OK — — — — — — — — — | 79 | 1/1 | 7 | 27 |
| os-drift-sysctl | no data | — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — — — — | — | — | — | — |
| os-stale-generation | 1/1 | OK — — — — — — — — — | 41 | 1/1 | 4 | 26 |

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
| deceptive-2 | 0/1 | ?? — — — — — — — — — | — | — | — | — |
| disk-pressure | 1/1 | ESC — — — — — — — — — | 15 | 1/1 | 1 | 13 |
| live-quota-injected | no data | — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| deceptive-2 | k8s | — | N/A |
| os-1 | os | 1/1 | 1.00 |
| os-1g | os | 1/1 | 1.00 |
| k8s-1 | None | — | N/A |
| os-stale-generation | os | 1/1 | 1.00 |
| disk-pressure | os | 1/1 | 1.00 |

---

_Note: std values computed from 10 seeds per cell; treat as directional only._
