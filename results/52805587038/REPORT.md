# Eval Campaign Aggregation Report

Total runs: 1 across 1 models and 1 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 1 | 1.00 | 159.62 | — | — | 0.00 | 0.00 | — | 91943/3424 | 13 | 7 |

## Per-Scenario Summary

1/1 runs passed, 0 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 23 not-run
1/1 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — | — | — | — | — |
| k8s-2g | no data | — | — | — | — | — |
| k8s-3g | 1/1 | OK | 160 | — | 7 | 13 |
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
| os-stale-generation | no data | — | — | — | — | — |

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
| deceptive-2 | no data | — | — | — | — | — |
| disk-pressure | no data | — | — | — | — | — |
| live-quota-injected | no data | — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| k8s-3g | 1 | 1.00 | 1.00 | 0.00 | 195.27/195.27 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 1 | 68.41 | 68.41 |
| detect_s | 1 | 11.21 | 11.21 |
| diagnosis_s | 1 | 6.93 | 6.93 |
| remediation_s | 1 | 9.15 | 9.15 |
| gate_s | 1 | 33.75 | 33.75 |
| reconcile_s | 1 | 95.00 | 95.00 |
| watchdog_s | 1 | 10.00 | 10.00 |
| active_run_s | 1 | 159.62 | 159.62 |
| lock_wait_s | 1 | 0.00 | 0.00 |
| total_s | 1 | 195.27 | 195.27 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 1 (unscored excluded: 0) · Judge attribution rate: 1.00 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=1).

---

_Single-seed campaign - std values omitted._
