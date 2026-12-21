# Runbook: AirqApiErrorBudgetFastBurn

- **Severity:** `page`
- **SLO:** 99.5% availability (`slo:sli_error:ratio_rate1h > 0.072` and `5m > 0.072`)

## Triage
1. Check Argo CD sync status and recent image SHA: `kubectl -n apps get pods -l app.kubernetes.io/name=airq-api`
2. Inspect `airq_fault_injection_active` metric or pod logs (`kubectl -n apps logs -l app.kubernetes.io/name=airq-api --tail=100`).
3. Verify if a recent PR introduced a regression or fault injection was left enabled.

## Mitigation
- Roll back the latest GitOps commit (`git revert`) and let Argo CD reconcile, or disable fault injection on port `8081`.
