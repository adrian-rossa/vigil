# Eval Campaign Aggregation Report

Total runs: 25 across 1 models and 6 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 25 | 0.04 | 10.70 | — | 0.60 (3/5) | 0.16 | 0.04 | 0.00 | 47106.45/1028.05 | 7.36 | 1.05 |

## Per-Scenario Summary

1/25 runs passed, 19 agent-failed, 3 infra-error, 0 gate-uncertain, 2 awaiting-review, 0 not-run
1/6 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-3g | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-5g | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — — — — — — — | — | — | — | — |
| k8s-rollback-1 | no data | — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 0/1 | ?? — — — — — — — — — — | — | 0/1 | 1 | 29 |
| os-1g | 0/11 | ?? ESC ESC ESC ?? ESC ESC ESC ESC ESC ESC | — | 1/1 | 2 | 22 |
| os-drift-sysctl | no data | — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — — — — — | — | — | — | — |
| os-stale-generation | 0/1 | ?? — — — — — — — — — — | — | 1/1 | 4 | 25 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — — — — — — — | — | — | — | — |
| cross-pair-1-noise | no data | — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | 0/1 | ?? — — — — — — — — — — | — | 0/1 | 7 | 11 |
| disk-pressure | 1/1 | ESC — — — — — — — — — — | 11 | 1/1 | 1 | 9 |
| live-quota-injected | no data | — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| deceptive-2 | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| os-1 | os | 0/1 | 0.00 |
| os-1g | os | 1/1 | 1.00 |
| os-stale-generation | os | 1/1 | 1.00 |
| disk-pressure | os | 1/1 | 1.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| deceptive-2 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| disk-pressure | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-stale-generation | 1 | — | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 5 | 12.97 | 35.58 |
| detect_s | 5 | 0.00 | 155.85 |
| diagnosis_s | 5 | 15.96 | 140.10 |
| remediation_s | 5 | 10.68 | 25.16 |
| gate_s | 3 | 0.00 | 0.00 |
| reconcile_s | 3 | 0.00 | 0.00 |
| watchdog_s | 5 | 179.81 | 515.21 |
| active_run_s | 5 | 203.75 | 747.02 |
| lock_wait_s | 5 | 0.00 | 631.00 |
| total_s | 5 | 204.00 | 811.00 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 5 (unscored excluded: 0) · Judge attribution rate: 0.80 · Rule-vs-Judge agreement: — (kappa=—, n=0).

---

_Note: std values computed from 11 seeds per cell; treat as directional only._
