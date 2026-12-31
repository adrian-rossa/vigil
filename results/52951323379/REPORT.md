# Eval Campaign Aggregation Report

Total runs: 9 across 1 models and 7 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 9 | 1.00 | 94.36 | 70.51 | 1.00 (3/3) | 0.00 | 0.00 | — | 124576.78/3130.78 | 17 | 5 |

## Per-Scenario Summary

9/9 runs passed, 0 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 15 not-run
7/7 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — | — | — | — | — |
| k8s-2g | no data | — — | — | — | — | — |
| k8s-3g | 1/1 | OK — | 152 | — | 7 | 14 |
| k8s-3g-noise | no data | — — | — | — | — | — |
| k8s-3g-stepped | no data | — — | — | — | — | — |
| k8s-4g | no data | — — | — | — | — | — |
| k8s-5g | no data | — — | — | — | — | — |
| k8s-cascade-1 | no data | — — | — | — | — | — |
| k8s-pair-1 | 2/2 | OK OK | 181 ± 20 | — | 7 | 16 |
| k8s-pair-1-noise | no data | — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — | — | — | — | — |
| k8s-rollback-1 | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 1/1 | OK — | 48 | 1/1 | 4 | 26 |
| os-1g | no data | — — | — | — | — | — |
| os-drift-sysctl | 1/1 | OK — | 36 | — | 4 | 18 |
| os-drift-sysctl-stepped | no data | — — | — | — | — | — |
| os-portrange-1 | no data | — — | — | — | — | — |
| os-stale-generation | 1/1 | OK — | 44 | 1/1 | 4 | 22 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 2/2 | OK OK | 93 ± 84 | — | 6 | 14 |
| cross-pair-1-noise | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — | — | — | — | — |
| disk-pressure | 1/1 | ESC — | 19 | 1/1 | 1 | 12 |
| live-quota-injected | no data | — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| os-drift-sysctl | os | — | N/A |
| cross-pair-1 | cross | — | N/A |
| os-1 | os | 1/1 | 1.00 |
| os-stale-generation | os | 1/1 | 1.00 |
| disk-pressure | os | 1/1 | 1.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 1 | 1.00 | 1.00 | 0.00 | 211.08/211.08 | 0.00 |
| disk-pressure | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-3g | 1 | 1.00 | 1.00 | 0.00 | 183.96/183.96 | 0.00 |
| k8s-pair-1 | 1 | 1.00 | 1.00 | 0.00 | 242.45/242.45 | 0.00 |
| os-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-drift-sysctl | 1 | 1.00 | 1.00 | 0.00 | 172.96/172.96 | 0.00 |
| os-stale-generation | 1 | — | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 7 | 15.19 | 68.97 |
| detect_s | 7 | 10.22 | 10.99 |
| diagnosis_s | 7 | 17.81 | 21.30 |
| remediation_s | 7 | 4.46 | 20.51 |
| gate_s | 7 | 0.00 | 81.67 |
| reconcile_s | 7 | 0.00 | 206.00 |
| watchdog_s | 7 | 16.07 | 21.52 |
| active_run_s | 7 | 47.98 | 362.98 |
| lock_wait_s | 7 | 0.00 | 30.00 |
| total_s | 7 | 172.96 | 242.45 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 9 (unscored excluded: 0) · Judge attribution rate: 1.00 · Rule-vs-Judge agreement: 1.00 (kappa=1.00, n=6).

---

_Note: std values computed from 2 seeds per cell; treat as directional only._
