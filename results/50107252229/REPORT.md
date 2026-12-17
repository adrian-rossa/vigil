# Eval Campaign Aggregation Report

Total runs: 7 across 1 models and 4 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 7 | 0.43 | 71.94 | 65.97 | 0.00 (0/1) | 0.14 | 0.00 | — | 64430.57/1475.86 | 10.57 | 3.71 |

## Per-Scenario Summary

3/7 runs passed, 4 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 17 not-run
2/4 scenarios passed all seeds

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
| k8s-cascade-1 | no data | — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — | — | — | — | — |
| os-1g | no data | — — — | — | — | — | — |
| os-drift-sysctl | 1/2 | KO OK — | 33 | 0/1 | 6 | 24 |
| os-drift-sysctl-stepped | no data | — — — | — | — | — | — |
| os-portrange-1 | 1/1 | OK — — | 35 | — | 8 | 16 |
| os-stale-generation | no data | — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 1/1 | OK — — | 148 | — | 7 | 10 |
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
| os-drift-sysctl | os | 0/1 | 0.00 |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1 | cross | — | N/A |
| k8s-1 | None | — | N/A |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 1 | 0.50 | 0.00 | 0.00 | —/— | 0.00 |
| os-drift-sysctl | 1 | 1.00 | 1.00 | 0.00 | 324.09/324.09 | 0.00 |
| os-portrange-1 | 1 | 1.00 | 1.00 | 0.00 | 124.88/124.88 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 3 | 0.14 | 69.33 |
| detect_s | 3 | 9.70 | 9.70 |
| diagnosis_s | 3 | 7.57 | 28.84 |
| remediation_s | 3 | 10.28 | 15.90 |
| gate_s | 2 | 0.00 | 0.00 |
| reconcile_s | 2 | 0.00 | 0.00 |
| watchdog_s | 3 | 124.32 | 149.30 |
| active_run_s | 3 | 148.11 | 204.27 |
| lock_wait_s | 3 | 0.00 | 32.00 |
| total_s | 3 | 184.00 | 324.09 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 4 (unscored excluded: 0) · Judge attribution rate: 0.75 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=4).

---

_Note: std values computed from 3 seeds per cell; treat as directional only._
