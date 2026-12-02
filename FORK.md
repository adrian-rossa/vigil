# About this Fork

This is a fork of [lucawalz/vigil](https://github.com/lucawalz/vigil), maintained by [Adrian Rossa](https://github.com/adrian-rossa) for a bachelor thesis at HdM Stuttgart (November 2026 – February 2027).

**Thesis title:** *Autonomous Multi-Layer Agentic Fault Diagnosis and Remediation on Declarative Infrastructure under Operational Load*

`vigil` is the result of Luca Walz's (@lucawalz) bachelor thesis. It diagnoses and repairs faults on a fully declarative NixOS/k3s cluster using LLM agents, typed MCP tools and GitOps, enabling transactional safety using rollbacks.

The goal of this work is to evaluate `vigil` under realistic conditions: several faults at once, across more than one layer, while operational load and background noise run. Baseline `vigil` handles one fault at a time, sequentially. For evaluation, `vigil`'s testbed was extended in `eval/` with multi-fault scenarios, stepped HTTP traffic, background noise, phase timers, and an LLM-as-a-Judge RCA evaluator porting [SREGym](https://github.com/SREGym/SREGym)'s checklist rubric (MIT).

The research questions:

| Question | Focus |
|---|---|
| **RQ1** | How accurately can the agent system isolate host- and operating-system-level root causes, such as resource exhaustion in NixOS, from secondary symptom alerts at the Kubernetes layer? |
| **RQ2** | What impact do other factors, such as transactional and declarative GitOps reconciliation mechanisms, have on the mean time to recovery (MTTR) and can their latency be reduced? |
| **RQ3** | To what extent can `vigil` be extended to handle concurrent multi-fault scenarios more effectively than baseline sequential processing, measured by root-cause accuracy, remediation success, MTTR, token cost, and configuration-collision rate? |

To improve concurrent fault-handling, a deterministic config-path lock is implemented. Instead of an LLM deciding whether two repairs collide, compare the target paths they touch as strings. Same path, run them in order. Different paths, run them in parallel. Declarative infrastructure makes this possible because the target state is deterministic code.

## Differences to upstream `vigil`

| Area | Owner |
|---|---|
| `agents/`, `mcp-servers/`, `common/`, `infra/nixos/`, `infra/terraform/` | upstream (`v1.1.0`, `576184a8`). Unmodified in baseline; `agents/` extended for multi-fault handling in the RQ3 series. |
| `eval/` multi-fault harness, stepped traffic, background noise, `score.py`, `timings.py`, `judge.py`, `MATRIX.md`, `no-vigil` mode | this work, based on the upstream eval harness |
| `infra/overlays/hetzner/.../apps/` `vigil-app` service & nginx config, `app-backend`, `internal-worker` | this work. testbed workloads only |
| `infra/overlays/hetzner/.../monitoring/` alert `for:` overrides, `KubeContainerOOMKilled` rule, Alertmanager routing | this work. measurement instrumentation only |
| `infra/agent-env.json` `VIGIL_BLOCK_ALERT_TRIGGERS`, `PROM_POLLER_ENABLED`, `ORCHESTRATOR_RUN_TIMEOUT_S` | this work. configuration only |
| `FORK.md`, `docs/thesis/` | this work. |

Improvement of the vigil-agent itself (Multi-fault handling, alert batching, HelmRelease resolution, plural diagnosis, deterministic config-path lock, cause-scoped watchdog) land in the second (`maineval` / RQ3) series, never in the baseline.

`main` is a copy of `upstream/main` plus this file. None of my code lands there.

## About Measurements

Two series, both starting from the same upstream commit/release, so the difference between them is only this works contribution, making it measurable.

```
baseline = upstream vigil v1.1.0 + multi-fault/load/noise testbed + latency & RCA scoring + series ref support
maineval = the same evaluation             + planned vigil Agent architectural Improvements (RQ3)
```

The baseline has to stay behaviour-neutral. The adapter injects faults, the probes observe, and neither touches how `vigil` diagnoses or repairs. Further changes will be documented.

The measured state is always a git tag. If you want to reproduce a number from this work, check out the tag named in the text, not the branch.

## Status

| Area | State |
|---|---|
| Base | pinned at upstream `v1.1.0` (`576184a8`) |
| Evaluation testbed | complete (14 Tier 1+2 thesis scenarios + 10 legacy controls) |
| Baseline run | completed (Thesis Scenarios: `baseline-2026-11-29`, Controls/Legacy Scenarios: `baseline-2026-12-02-controls`) |
| Main evaluation (RQ3) | in progress on `feat/rq3-multi-fault-remediation` (December 2026) |

## If you are here for `vigil` itself

Read the [upstream README](README.md) and [docs/adr/](docs/adr/). This fork does not change the system, only how it is tested. Upstream's [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) and [AI-USAGE.md](AI-USAGE.md) all still apply as written.

If you want to cite the system, cite `vigil`. If you want to cite the evaluation under concurrent multi-layer faults, cite this thesis and the tag.
