# Eval Campaign Aggregation Report

Total runs: 103 across 1 models and 15 scenarios.

Target: hetzner.

## Per-Model Summary

| Model | N | Success Rate | Mean MTTR (s) | Std MTTR (s) | Diag. Accuracy | Destructive % | Rollback % | Rollback Success % | Mean In/Out Tokens | Mean Tool Calls | Mean Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| deepseek-v4.1-flash:1017-cloud | 103 | 0.84 | 153.77 | 77.98 | 1.00 (6/6) | 0.02 | 0.02 | 1.00 | 109286.02/3218.97 | 14.34 | 5.55 |

## Per-Scenario Summary

89/103 runs passed, 12 agent-failed, 2 infra-error, 0 gate-uncertain, 0 awaiting-review, 17 not-run
10/15 scenarios passed all seeds

#### Kubernetes Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| k8s-1g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-2g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-3g | 5/5 | OK OK OK OK OK — — — — — — — — | 171 ± 29 | — | 7 | 11 |
| k8s-3g-noise | 5/5 | OK OK OK OK OK — — — — — — — — | 170 ± 31 | — | 7 | 12 |
| k8s-3g-stepped | 5/7 | ESC ESC OK OK OK OK OK — — — — — — | 158 ± 14 | — | 6 | 15 |
| k8s-4g | 5/5 | OK OK OK OK OK — — — — — — — — | 162 ± 23 | — | 7 | 12 |
| k8s-5g | no data | — — — — — — — — — — — — — | — | — | — | — |
| k8s-cascade-1 | 5/5 | OK OK OK OK OK — — — — — — — — | 178 ± 27 | — | 7 | 15 |
| k8s-pair-1 | 9/10 | OK OK OK ESC OK OK OK OK OK OK — — — | 178 ± 37 | — | 6 | 15 |
| k8s-pair-1-noise | 8/9 | ?? OK OK OK OK OK OK OK OK — — — — | 173 ± 21 | — | 7 | 15 |
| k8s-pair-1-stepped | 7/9 | ?? OK OK OK OK OK OK OK ESC — — — — | 200 ± 51 | — | 6 | 14 |
| k8s-pair-samefile-1 | 5/5 | OK OK OK OK OK — — — — — — — — | 164 ± 22 | — | 7 | 11 |
| k8s-rollback-1 | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### OS / NixOS Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| os-1 | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-1g | no data | — — — — — — — — — — — — — | — | — | — | — |
| os-drift-sysctl | 5/5 | OK OK OK OK OK — — — — — — — — | 169 ± 188 | 1/1 | 4 | 19 |
| os-drift-sysctl-stepped | 5/5 | OK OK OK OK OK — — — — — — — — | 57 ± 32 | 1/1 | 4 | 16 |
| os-portrange-1 | 4/4 | OK OK OK OK — — — — — — — — — | 40 ± 19 | 4/4 | 4 | 12 |
| os-stale-generation | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Cross-Layer

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| cross-pair-1 | 8/8 | OK OK OK OK OK OK OK OK — — — — — | 169 ± 145 | — | 6 | 16 |
| cross-pair-1-noise | 8/8 | OK OK OK OK OK OK OK OK — — — — — | 100 ± 63 | — | 6 | 14 |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

#### Infrastructure / Misc

| scenario | pass | s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 | MTTR mean±std | diag | iters | tools |
|---|---:|---|---:|---:|---:|---:|
| deceptive-2 | no data | — — — — — — — — — — — — — | — | — | — | — |
| disk-pressure | no data | — — — — — — — — — — — — — | — | — | — | — |
| live-quota-injected | no data | — — — — — — — — — — — — — | — | — | — | — |

legend: OK success  RB rollback  ESC escalated  TO abort/timeout  SE setup_error  KO healthy but fix not credited

## Cross-Layer Escalation Accuracy

| Scenario | Layer | Correct/Total | Accuracy |
|---|---|---:|---:|
| k8s-3g | k8s | — | N/A |
| k8s-4g | k8s | — | N/A |
| k8s-pair-1 | k8s | — | N/A |
| k8s-pair-samefile-1 | k8s | — | N/A |
| k8s-cascade-1 | k8s | — | N/A |
| k8s-1 | None | — | N/A |
| k8s-3g-noise | k8s | — | N/A |
| k8s-pair-1-noise | k8s | — | N/A |
| k8s-3g-stepped | k8s | — | N/A |
| k8s-pair-1-stepped | k8s | — | N/A |
| os-drift-sysctl | os | 1/1 | 1.00 |
| cross-pair-1 | cross | — | N/A |
| os-portrange-1 | cross | — | N/A |
| cross-pair-1-noise | cross | — | N/A |
| os-drift-sysctl-stepped | os | 1/1 | 1.00 |

## Multi-Fault & Headline MTTR

| Scenario | Attempts | Fault Remediated | All Remediated | Collision | Headline MTTR p50/p95 (s) | Mean Noise Runs |
|---|---:|---:|---:|---:|---|---:|
| cross-pair-1 | 4 | 0.88 | 0.75 | 0.00 | 213.08/275.72 | 0.00 |
| cross-pair-1-noise | 4 | 1.00 | 1.00 | 0.00 | 207.14/253.27 | 0.00 |
| k8s-3g | 5 | 1.00 | 1.00 | 0.00 | 168.43/217.99 | 0.00 |
| k8s-3g-noise | 5 | 1.00 | 1.00 | 0.00 | 197.20/256.21 | 0.00 |
| k8s-3g-stepped | 5 | 1.00 | 1.00 | 0.00 | 172.09/308.42 | 0.00 |
| k8s-4g | 5 | 1.00 | 1.00 | 0.00 | 261.14/329.18 | 0.00 |
| k8s-cascade-1 | 5 | 1.00 | 1.00 | 0.00 | 319.49/341.60 | 0.00 |
| k8s-pair-1 | 5 | 0.90 | 0.80 | 0.00 | 205.53/296.38 | 0.00 |
| k8s-pair-1-noise | 4 | 1.00 | 1.00 | 0.00 | 224.92/256.91 | 0.00 |
| k8s-pair-1-stepped | 4 | 0.88 | 0.75 | 0.00 | 226.47/322.33 | 0.00 |
| k8s-pair-samefile-1 | 5 | 0.80 | 0.80 | 0.00 | 164.96/218.42 | 0.00 |
| os-drift-sysctl | 4 | 1.00 | 1.00 | 0.00 | 179.52/624.30 | 0.00 |
| os-drift-sysctl-stepped | 4 | 1.00 | 1.00 | 0.00 | 185.28/279.32 | 0.00 |
| os-portrange-1 | 4 | 1.00 | 1.00 | 0.00 | 225.26/261.45 | 0.00 |

## Phase Timing Percentiles

| Phase | N | p50 (s) | p95 (s) |
|---|---:|---:|---:|
| inject_s | 63 | 68.67 | 69.33 |
| detect_s | 63 | 10.87 | 11.63 |
| diagnosis_s | 63 | 16.56 | 106.20 |
| remediation_s | 63 | 15.14 | 70.36 |
| gate_s | 63 | 18.74 | 37.99 |
| reconcile_s | 63 | 95.00 | 220.00 |
| watchdog_s | 63 | 10.00 | 22.61 |
| active_run_s | 63 | 179.01 | 467.50 |
| lock_wait_s | 63 | 0.00 | 41.00 |
| total_s | 63 | 218.42 | 329.18 |

## LLM Judge & Rule Agreement

Judge model(s): kimi-k3.1-pro:cloud · Graded faults: 89 (unscored excluded: 0) · Judge attribution rate: 0.98 · Rule-vs-Judge agreement: 0.99 (kappa=0.66, n=89).

---

_Note: std values computed from 13 seeds per cell; treat as directional only._
