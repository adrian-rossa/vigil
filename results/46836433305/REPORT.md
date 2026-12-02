# Eval Campaign Aggregation Report

Total runs: 5 across 1 models and 5 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 5 | 0.00 | — | — | — | 0.00 | 0.00 | — | 0/0 | 0 | 0 |

## Per-Scenario Summary

0/5 runs passed, 0 agent-failed, 5 infra-error, 0 gate-uncertain, 0 awaiting-review, 19 not-run
0/5 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — | — | — | — | — |
| k8s-2g | no data | — | — | — | — | — |
| k8s-3g | no data | — | — | — | — | — |
| k8s-3g-noise | no data | — | — | — | — | — |
| k8s-3g-stepped | no data | — | — | — | — | — |
| k8s-4g | no data | — | — | — | — | — |
| k8s-5g | no data | — | — | — | — | — |
| k8s-cascade-1 | no data | — | — | — | — | — |
| k8s-pair-1 | no data | — | — | — | — | — |
| k8s-pair-1-noise | no data | — | — | — | — | — |
| k8s-pair-1-stepped | no data | — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — | — | — | — | — |
| k8s-rollback-1 | no data | — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — | — | — | — | — |
| os-1g | no data | — | — | — | — | — |
| os-drift-sysctl | no data | — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — | — | — | — | — |
| os-portrange-1 | no data | — | — | — | — | — |
| os-stale-generation | 0/1 | TO | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — | — | — | — | — |
| cross-pair-1-noise | no data | — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | 0/1 | ?? | — | — | — | — |
| disk-pressure | 0/1 | TO | — | — | — | — |
| live-quota-injected | no data | — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-1 | None | — | N/A |
| deceptive-2 | k8s | — | N/A |
| os-1os-1g | None | — | N/A |
| os-stale-generation | os | — | N/A |
| disk-pressure | os | — | N/A |

---

_Single-seed campaign - std values omitted._
