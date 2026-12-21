# Runbook: AirqApiErrorBudgetSlowBurn

- **Severity:** `ticket`
- **SLO:** 99.5% availability (`slo:sli_error:ratio_rate6h > 0.03` and `30m > 0.03`)

## Triage
1. Break down `http_requests_total{job="airq-api",status_code=~"5.."}` by `route` to isolate failing endpoints.
2. Check pod restarts and OOMKilled events (`kubectl -n apps describe pods -l app.kubernetes.io/name=airq-api`).

## Mitigation
- File a bug with failing route logs and schedule patch release before error budget exhausts.
