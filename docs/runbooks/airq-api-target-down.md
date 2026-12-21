# Runbook: AirqApiTargetDown

- **Severity:** `page`
- **Condition:** `up{job="airq-api"} == 0` for 2m

## Triage
1. Check pod readiness and endpoints (`kubectl -n apps get endpoints -l app.kubernetes.io/name=airq-api`).
2. Verify `NetworkPolicy` allows Prometheus namespace ingress to port `8081`.
3. Check pod events for CrashLoopBackOff or probe failures.
