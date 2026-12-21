# Runbook: ArgoCdAppDegraded

- **Severity:** `ticket`
- **Condition:** Argo CD application health is `Degraded` or `OutOfSync`.

## Triage
1. Inspect `kubectl -n argocd get applications` and `argocd app get <app>`.
2. Check Kubernetes events in target namespace for failed image pulls, invalid manifests, or resource quotas.
