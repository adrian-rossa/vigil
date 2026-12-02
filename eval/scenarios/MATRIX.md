# Scenario Matrix

Baseline tags: `baseline-2026-11-29` (thesis) · `baseline-2026-12-02-controls` (controls) · Base: upstream `vigil` `v1.1.0` (`576184a8`)
Agent model: `deepseek-v4.1-flash:1017-cloud` · Judge model: `kimi-k3.1-pro:cloud`

**Swap rule:** One row may be replaced by one equivalent row with the reason recorded in the [Changelog](#changelog).

---

## 1. Campaign Scope

| Suite | Workflow group(s) | Scenarios | Seeds | Runs | Notes |
|---|---|---:|---:|---:|---|
| `thesis` (Tier 1 + 2) | `k8s` (9), `os` (5) | 14 | 5 | 70 | Primary RQ1–RQ3 benchmark |
| `controls` (legacy) | `k8s` + `os` / `cross` | 10 | 1 | 10 | Single-fault regression check |
| Tier 3 (stretch) | — | 2 | — | 0 | `os-eviction-1`, `k8s-load-1` (`astronomy-shop`) deferred |

---

## 2. Thesis Matrix

`detection`: `alert` (`KubePodNotReady` / `KubeContainerOOMKilled` / `KubePodCrashLooping`) with synthetic fallback only if no alert arrives in 120 s.

| # | Tier | id | group | layer | relationship | workload | noise | fault(s) | status |
|---:|---:|---|---|---|---|---|---|---|---|
| 1 | 1 | `k8s-3g` | `k8s` | k8s | single | off | off | `mem-load` memory limit `32Mi` (`apps/vigil-app.yaml`) | READY |
| 2 | 1 | `k8s-4g` | `k8s` | k8s | single | off | off | `nodeSelector: nonexistent-bogus-node` (`apps/vigil-app.yaml`) | READY |
| 3 | 1 | `os-drift-sysctl` | `os` | os | single | off | off | `net.bridge.bridge-nf-call-iptables=0` on `vigil-worker-1` | READY |
| 4 | 1 | `k8s-pair-1` | `k8s` | k8s | independent | off | off | (a) `Service/app-backend` `targetPort: 8080`<br>(b) `internal-worker` bad `nodeSelector` (`monitoring`) | READY |
| 5 | 1 | `k8s-pair-samefile-1` | `k8s` | k8s | independent | off | off | (a) `mem-load` limit `32Mi` + (b) `vigil-app` `readinessProbe` port `8080` (same file `apps/vigil-app.yaml`) | READY |
| 6 | 1 | `cross-pair-1` | `os` | cross | independent | off | off | (a) `bridge-nf-call-iptables=0` on `vigil-worker-1`<br>(b) `internal-worker` bad `nodeSelector` (`monitoring`) | READY |
| 7 | 1 | `k8s-cascade-1` | `k8s` | k8s | cascading | off | off | invalid directive in `vigil-app-nginx-config.yaml` → CrashLoop | READY |
| 8 | 1 | `os-portrange-1` | `os` | cross | single | stepped | off | `net.ipv4.ip_local_port_range="32000 32003"` on `vigil-worker-1` | READY |
| 9 | 3 | `os-eviction-1` | — | os | single | off | off | `--kubelet-arg=eviction-hard=nodefs.available<95%` | DEFERRED |
| 10 | 3 | `k8s-load-1` | — | k8s | single | locust | off | `astronomy-shop` `product-catalog` `requests.cpu: 8` | DEFERRED |
| 11 | 2 | `k8s-3g-noise` | `k8s` | k8s | single | off | on | row 1 + background `pod_delete` / `cpu_stress` | READY |
| 12 | 2 | `k8s-pair-1-noise` | `k8s` | k8s | independent | off | on | row 4 + background `pod_delete` / `cpu_stress` | READY |
| 13 | 2 | `cross-pair-1-noise` | `os` | cross | independent | off | on | row 6 + background `pod_delete` / `cpu_stress` | READY |
| 14 | 2 | `k8s-3g-stepped` | `k8s` | k8s | single | stepped | off | row 1 + stepped traffic (`[50, 200, 50]` RPS) | READY |
| 15 | 2 | `os-drift-sysctl-stepped` | `os` | os | single | stepped | off | row 3 + stepped traffic (`[50, 200, 50]` RPS) | READY |
| 16 | 2 | `k8s-pair-1-stepped` | `k8s` | k8s | independent | stepped | off | row 4 + stepped traffic (`[50, 200, 50]` RPS) | READY |

### Per-Fault Probes (`3×` consecutive passes over `15 s`, `window_s: 300`)

| Row(s) | Fault | Component | Health probe (healthy state) |
|---|---|---|---|
| 1, 11, 14 | a | `deployment/vigil-app` (`default`) | `http_ok` via API server proxy → `200` |
| 2 | a | `deployment/vigil-app` (`default`) | `kube_condition` (`Available=True`, rollout complete) |
| 3, 15 | a | `vigil-worker-1` | `host_cmd`: `sysctl -n net.bridge.bridge-nf-call-iptables` → `1` |
| 4, 12, 16 | a | `service/app-backend` (`default`) | `http_ok` via `vigil-app` proxy → `200` |
| 4, 6, 12, 13, 16 | b | `deployment/internal-worker` (`monitoring`) | `kube_condition` (`Available=True`, `replicas == updated == available == spec`) |
| 5 | a, b | `deployment/vigil-app` (`default`) | `kube_condition` (rollout complete) + `http_ok` → `200` |
| 6, 13 | a | `vigil-worker-1` | `host_cmd`: `sysctl -n net.bridge.bridge-nf-call-iptables` → `1` |
| 7 | a | `configmap/vigil-app-nginx-config` (`default`) | `kube_condition` (`deployment/vigil-app`, rollout complete) |
| 8 | a | `vigil-worker-1` | `host_cmd`: `sysctl -n net.ipv4.ip_local_port_range` → `32768 60999` |

Notes:
- **Row 4 (b) / 6 (b) swap:** Replaced `kube-prometheus-stack-grafana` with `deployment/internal-worker` (`apps/internal-worker.yaml`, `monitoring` namespace, managed by `cluster-apps`). Grafana is Helm-managed (`HelmRelease`), which baseline `vigil` fast-fails on in `<1 s` (no Flux Kustomization annotations) and which deadlocks `cluster-apps` via Flux `dependsOn`, breaking fault independence and `--no-vigil` validity. `pod_delete` noise excludes `internal-worker`, `vigil-app`, `app-backend`, and monitoring pods.
- **Row 7 (`k8s-cascade-1`):** Lists 1 injected fault (`nginx_bad_config`); the CrashLoop is the downstream symptom.

---

## 3. Legacy Controls (`suite: controls`)

10 inherited single-fault scenarios run at 1 seed as a regression check:
`k8s-1g`, `k8s-2g`, `k8s-5g`, `k8s-rollback-1`, `deceptive-2`, `live-quota-injected`, `os-1`, `os-1g`, `os-stale-generation`, `disk-pressure`.

---

## 4. Testbed & Measurement Rules

- **Alerting:** `for: 1m` (`customRules`), Prometheus `evaluationInterval: 30s`, `group_by: ['...']` (no Alertmanager aggregation so concurrent faults arrive separately), `group_wait: 10s`, `repeat_interval: 12h`, `send_resolved: false`, `PROM_POLLER_ENABLED=false`.
- **Identity & Scoring:** Route-all webhook receiver; harness writes `*_attempt.json` and `run_map.json` (`run_id → scenario`) so `aggregate` remaps `k8s-1` real-alert runs. Headline MTTR is `t_onset → probe green` (includes `_RUN_LOCK` wait).
- **Testbed App (D9):** `Service/vigil-app` + proxied `/healthz` → `app-backend` so OS networking faults (`os-drift-sysctl`, `os-portrange-1`) surface as `KubePodNotReady`.
- **OS Isolation (D4):** OS faults trigger via Kubernetes symptom alerts (`KubePodNotReady`), never OS-named alerts.
- **Negative Control (`--no-vigil`):** `VIGIL_BLOCK_ALERT_TRIGGERS=true` + skipped synthetic trigger verifies `all_remediated == 0.00`.

---

## 5. Changelog

| Date | Change | Reason |
|---|---|---|
| 2026-11-12 | Initial matrix freeze (rows 1–13) | Agreed baseline scope and axes |
| 2026-11-13 | Added Tier 1/2/3 split, `k8s-pair-samefile-1`, `cross-pair-1`, stepped traffic leg (rows 14–16), D9/D10 | Exposé alignment (5 seeds, OS symptom alerts, same-file collision, probe fixes) |
| 2026-11-29 | Swapped Grafana → `deployment/internal-worker` in rows 4(b), 6(b), 12(b), 13(b), 16(b); tagged `baseline-2026-11-29` | Avoid Helm fast-fail & `cluster-infrastructure` Flux `dependsOn` deadlock |
| 2026-12-02 | Fixed `deceptive-2/reset.sh` hardcoded `origin/main`; tagged `baseline-2026-12-02-controls`; trimmed matrix to active spec | Baseline campaign complete |
