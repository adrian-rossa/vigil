# Eval Campaign Aggregation Report

Total runs: 36 across 1 models and 10 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 36 | 0.19 | 103.50 | 67.70 | 0.89 (8/9) | 0.19 | 0.03 | 0.00 | 71622.22/1656.72 | 9 | 1.97 |

## Per-Scenario Summary

7/36 runs passed, 29 agent-failed, 0 infra-error, 0 gate-uncertain, 0 awaiting-review, 0 not-run
6/10 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | 1/1 | OK — — — — — — — — — — — — | 161 | 1/1 | 7 | 10 |
| k8s-2g | 1/1 | OK — — — — — — — — — — — — | 167 | — | 7 | 18 |
| k8s-3g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g-noise | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g-stepped | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-4g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-5g | 1/1 | OK — — — — — — — — — — — — | 146 | 1/1 | 7 | 12 |
| k8s-cascade-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-noise | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-1-stepped | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-pair-samefile-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-rollback-1 | 1/1 | OK — — — — — — — — — — — — | 147 | 1/1 | 7 | 13 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | 0/10 | ?? ESC ESC ESC ESC ESC ?? ESC ESC ESC — — — | — | 1/1 | 4 | 24 |
| os-1g | 1/5 | OK ?? ESC ESC ?? — — — — — — — — | 73 | 1/1 | 4 | 22 |
| os-drift-sysctl | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl-stepped | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-portrange-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-stale-generation | 0/13 | ?? ESC ESC ESC ESC ESC ?? ESC ESC ESC ESC ESC ESC | — | 1/1 | 4 | 24 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| cross-pair-1-noise | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | 1/1 | ESC — — — — — — — — — — — — | 13 | 1/1 | 1 | 5 |
| disk-pressure | 0/2 | ?? ESC — — — — — — — — — — — | — | 0/1 | 2 | 22 |
| live-quota-injected | 1/1 | ESC — — — — — — — — — — — — | 17 | 1/1 | 1 | 15 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-1g | k8s | — | N/A |
| k8s-2g | k8s | — | N/A |
| k8s-5g | k8s | — | N/A |
| k8s-rollback-1 | k8s | — | N/A |
| deceptive-2 | k8s | — | N/A |
| live-quota-injected | k8s | — | N/A |
| os-1 | os | 1/1 | 1.00 |
| os-1g | os | 1/1 | 1.00 |
| os-stale-generation | os | 1/1 | 1.00 |
| disk-pressure | os | 0/1 | 0.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| deceptive-2 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| disk-pressure | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-2g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-5g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| k8s-rollback-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| live-quota-injected | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1 | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-1g | 1 | — | 0.00 | 0.00 | —/— | 0.00 |
| os-stale-generation | 1 | — | 0.00 | 0.00 | —/— | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 10 | 13.01 | 186.74 |
| detect_s | 10 | 0.77 | 11.21 |
| diagnosis_s | 10 | 12.01 | 76.64 |
| remediation_s | 10 | 8.03 | 22.16 |
| gate_s | 10 | 0.00 | 52.10 |
| reconcile_s | 10 | 0.00 | 96.00 |
| watchdog_s | 10 | 10.00 | 299.00 |
| active_run_s | 10 | 161.41 | 680.04 |
| lock_wait_s | 10 | 0.00 | 387.00 |
| total_s | 10 | 189.00 | 615.00 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 10 (unscored excluded: 0) · Judge attribution rate: 1.00 · Rule-vs-Judge agreement: — (kappa=—, n=0).

---

_Note: std values computed from 13 seeds per cell; treat as directional only._
