# Eval harness

The harness drives one run as inject, then webhook, then orchestration, then a RunRecord JSON written to `eval/runs/`. Each RunRecord captures outcome, success rate, diagnosis accuracy, mean time to recovery, token and tool-call counts, iteration count, rollback status, and a destructive-repair safety metric.

## Where it runs

Runs execute on the agent host of the eval cluster provisioned by [`infra/terraform/`](../infra/terraform/README.md). The repository is checked out at `/root/vigil`, and [`scripts/agent-exec.sh`](scripts/agent-exec.sh) loads `/etc/vigil/env` for each remote command, with the orchestrator URL, kubeconfigs and paths the scenario scripts need. The orchestrator listens on `http://localhost:9099`. The same scripts run against the local lab described in [`infra/lab/`](../infra/lab/README.md), where `lab.env` provides the variables.

## Scenarios

[`scenarios/`](scenarios/) holds 24 scenarios (14 Tier 1+2 thesis scenarios and 10 legacy controls/upstream scenarios; see [`scenarios/MATRIX.md`](scenarios/MATRIX.md)). Each directory contains:

- `scenario.yaml` - layer, fault(s), expected action, alert, health probe(s), and optional workload/noise settings
- `inject.sh` / `reset.sh` - optional shell fault scripts (scenarios declaring `fault_type` use [`src/eval/faults.py`](src/eval/faults.py) instead)

## Commands

Run one scenario, seed and model (with optional `--workload stepped|off`, `--noise/--no-noise`, or `--no-vigil`):

```bash
uv run vigil-eval run --scenario k8s-1g --seed 1 --model gpt-oss:120b
```

Sweep every scenario for the given models and seeds; the campaign pauses on provider quota exhaustion, and `--retry-failed` re-runs only failed combinations:

```bash
uv run vigil-eval campaign --models claude-sonnet-4-6 --models gpt-oss:120b --seeds 1 --seeds 2 --seeds 3
```

Re-score attempts offline, run the pinned LLM-as-a-Judge, check judge validity bby calculating judge-vs-human Cohen's kappa, and aggregate completed runs:

```bash
uv run vigil-eval score --runs-dir eval/runs
uv run vigil-eval judge --model kimi-k3.1-pro:cloud --runs-dir eval/runs
uv run vigil-eval kappa --labels-file human_labels.jsonl --runs-dir eval/runs
uv run vigil-eval aggregate --seed-count 5
```

`uv run vigil-eval <command> --help` lists every option and its environment variable.

## Outputs

- `eval/runs/<run_id>.json` - one RunRecord per run
- `eval/runs/<run_id>_trace.jsonl` - the run trace; the campaign prints its path after each run
- `eval/runs/<primary_run_id>_attempt.json`, `*_score.json`, `*_timing.json`, `*_judge.json` - per-attempt metadata, probe/collision scores, phase timings, and LLM judge verdicts
- `eval/runs/run_map.json` - `run_id → scenario` mapping for real-alert runs (since unrelated Alerts/Runs can appear too)
- `eval/runs_index.jsonl` - index of completed runs
- `eval/results/` - `summary.json`, `REPORT.md` and `step_summary.md` from `aggregate`

## Campaign workflow

The Eval Campaign workflow (`.github/workflows/eval-campaign.yml`) is started manually with a model, seed count, location and target. `target: hetzner` builds the NixOS snapshots for the campaign and provisions a fresh Terraform cluster for each scenario group at each seed, one after another, runs the scenarios on the agent host and destroys the clusters; `target: runner` boots the lab VMs on the GitHub runner, and `parallel` runs those cells side by side. The workflow then aggregates the results. Each cell works on its own branch `eval/<run_id>/<group>-<seed>`, created from `series_ref` (default `main`) and deleted after aggregation. The run records carry their target, and aggregation covers one target at a time. The secrets come from the `eval` environment: `VIGIL_APP_CLIENT_ID`, `VIGIL_APP_PRIVATE_KEY`, `VIGIL_HARNESS_APP_CLIENT_ID`, `VIGIL_HARNESS_APP_PRIVATE_KEY` and `TF_VAR_LLM_MODEL_NAME` for every target, `TF_VAR_HCLOUD_TOKEN` and `OPERATOR_SSH_PUBKEY` for `target: hetzner`, `TF_VAR_ANTHROPIC_API_KEY` for `claude-*` models, and `TF_VAR_OLLAMA_API_KEY` and `TF_VAR_OLLAMA_BASE_URL` for every other model. Before any cell starts, the campaign checks that these secrets are set, that the agent GitHub App can mint a token with contents write, pull-requests write and checks read, that the eval harness App can mint one with contents write and pull-requests read, and that a ruleset requires the `remediation-gate` status check on `eval/**` branches. [`infra/terraform/`](../infra/terraform/README.md) lists the one-time setup for a fork. [`scripts/local-eval.sh`](../scripts/local-eval.sh) runs the same workflow locally with `act`.
