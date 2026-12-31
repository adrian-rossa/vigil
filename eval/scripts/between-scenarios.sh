#!/usr/bin/env bash
set -euo pipefail

: "${EVAL_RUNNER_KUBECONFIG:?EVAL_RUNNER_KUBECONFIG must be set}"

PREV_SCENARIO="${1:?Usage: between-scenarios.sh <previous-scenario-id> <group-name>}"
GROUP="${2:?Usage: between-scenarios.sh <previous-scenario-id> <group-name>}"

: "${PREV_RUN_ID:?PREV_RUN_ID must be set}"

REPO_ROOT="${VIGIL_REPO_ROOT:-/root/vigil}"
AGENT_HOST="${AGENT_HOST:-}"
SSH_KEY="${SSH_KEY_PATH:-/root/.ssh/id_ed25519}"
SSH_USER="${SSH_USER:-root}"
EVAL_BRANCH="${VIGIL_EVAL_BRANCH:-chore/eval-cluster-baseline}"

echo "between-scenarios: prev=$PREV_SCENARIO group=$GROUP" >&2

echo "between-scenarios: stop vigil-orchestrator before reset" >&2
if [ -n "$AGENT_HOST" ]; then
  ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    "$SSH_USER@$AGENT_HOST" \
    "systemctl stop vigil-orchestrator.service" \
    || echo "between-scenarios: orchestrator stop failed, continuing" >&2
else
  read -r -a STOP_CMD <<< "${VIGIL_ORCHESTRATOR_STOP_CMD:-systemctl stop vigil-orchestrator.service}"
  "${STOP_CMD[@]}" \
  || echo "between-scenarios: orchestrator stop failed, continuing" >&2
fi

echo "between-scenarios: step 0/6 - reset $EVAL_BRANCH to origin/main" >&2
"$REPO_ROOT/eval/scripts/reset-eval-baseline.sh"

RESET_SCRIPT="$REPO_ROOT/eval/scenarios/$PREV_SCENARIO/reset.sh"
if [ -x "$RESET_SCRIPT" ]; then
  echo "between-scenarios: step 2/6 - running $RESET_SCRIPT" >&2
  "$RESET_SCRIPT" 1 || echo "between-scenarios: reset.sh exited non-zero, continuing" >&2
else
  echo "between-scenarios: skip step 2/6 - $RESET_SCRIPT not executable" >&2
fi

echo "between-scenarios: step 3/6 - flux force-reconcile" >&2
kubectl --kubeconfig "$EVAL_RUNNER_KUBECONFIG" \
  annotate kustomization flux-system -n flux-system \
  "reconcile.fluxcd.io/requestedAt=$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --overwrite || echo "between-scenarios: flux reconcile annotation failed, continuing" >&2

if [ "$GROUP" = "cross" ] || [ "$GROUP" = "os" ]; then
  echo "between-scenarios: step 4/6 - nixos-rebuild switch on workers" >&2
  for host in vigil-worker-1 vigil-worker-2; do
    ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      "$SSH_USER@$host" \
      "git -C /opt/nixos-config fetch origin && git -C /opt/nixos-config reset --hard origin/$EVAL_BRANCH && flock /var/lock/vigil-nixos-rebuild nixos-rebuild switch --flake /opt/nixos-config#\$(cat /etc/vigil/flake-attr) && (systemctl stop rollback-gate.timer 2>/dev/null || true) && systemctl restart systemd-sysctl.service" \
      || echo "between-scenarios: nixos-rebuild on $host failed, continuing" >&2
  done
else
  echo "between-scenarios: step 4/6 - skipped (group=$GROUP)" >&2
fi

echo "between-scenarios: wait for vigil-app rollout before starting orchestrator" >&2
kubectl --kubeconfig "$EVAL_RUNNER_KUBECONFIG" \
  rollout status deployment/vigil-app -n default --timeout=180s \
  || echo "between-scenarios: vigil-app rollout wait timeout, continuing" >&2

echo "between-scenarios: step 4.5/6 - reset Alertmanager notification state" >&2
kubectl --kubeconfig "$EVAL_RUNNER_KUBECONFIG" \
  delete pod -n monitoring -l app.kubernetes.io/name=alertmanager --ignore-not-found --wait=false \
  || echo "between-scenarios: alertmanager pod delete failed, continuing" >&2
sleep 5
kubectl --kubeconfig "$EVAL_RUNNER_KUBECONFIG" \
  rollout status statefulset/alertmanager-kube-prometheus-stack-alertmanager -n monitoring --timeout=120s \
  || echo "between-scenarios: alertmanager ready wait timeout, continuing" >&2
 
echo "between-scenarios: step 5/6 - start vigil-orchestrator" >&2
if [ -n "$AGENT_HOST" ]; then
  ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    "$SSH_USER@$AGENT_HOST" \
    "systemctl start vigil-orchestrator.service"
else

  START_ORCH_CMD="${VIGIL_ORCHESTRATOR_START_CMD:-${VIGIL_ORCHESTRATOR_RESTART_CMD:-systemctl start vigil-orchestrator.service}}"
    read -r -a START_CMD <<< "$START_ORCH_CMD"
    "${START_CMD[@]}" \
      || echo "between-scenarios: orchestrator start failed, continuing" >&2
fi

echo "between-scenarios: step 6/6 - health gate" >&2
HEALTH_GATE="$REPO_ROOT/eval/scripts/health-gate.sh"
exec "$HEALTH_GATE" "$EVAL_RUNNER_KUBECONFIG"
