# Estado

Última actualización: 2026-12-21

## Hecho
- M1 construido localmente: `airq-api` (FastAPI, puerto público 8080 y puerto admin/observabilidad 8081), métricas RED con protección de cardinalidad (`route="unmatched"`), `/healthz` y `/readyz`, inyección de fallos protegida por `ENABLE_FAULT_INJECTION`, tests con `pytest`, `Dockerfile` endurecido y job `app` en `.github/workflows/ci.yml`.

## Próximos hitos
- M2: Helm chart `charts/airq-api`, `helm-unittest`, `kubeconform`, reglas SLO Prometheus + `promtool test rules`, dashboard JSON y runbooks.
- M3: `kind/cluster.yaml`, Terraform `argocd-bootstrap`, Argo CD App-of-Apps y `kube-prometheus-stack`.
- M4: Suite `tests/e2e/` y workflow `.github/workflows/e2e.yml`.
- M5: Módulo `eks-cluster` con `terraform test`, ADRs y README final.
