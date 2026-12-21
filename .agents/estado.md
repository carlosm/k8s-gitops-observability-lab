# Estado — k8s-gitops-observability-lab

- **M1–M5 completados:**
  - **M1:** Servicio `airq-api` FastAPI con puertos `:8080`/`:8081`, métricas RED con guardia de cardinalidad, inyección de fallos y tests.
  - **M2:** Chart Helm con hardening, `helm-unittest`, `kubeconform`, reglas SLO `promtool test rules`, dashboard Grafana y runbooks.
  - **M3:** `kind`, módulo `terraform/modules/argocd-bootstrap` con `bootstrap.tftest.hcl`, App-of-Apps y `kube-prometheus-stack`.
  - **M4:** Suite `tests/e2e/` real en GitHub Actions (`kind` + Argo CD + Prometheus + Alertmanager) y script de diagnóstico.
  - **M5:** Módulo `terraform/modules/eks-cluster` (AL2023, auth `API`, Pod Identity, `eks.tftest.hcl`), `terraform/envs/aws-eks` (`use_lockfile`), `observability/contract.yaml`, ADRs `0001..0006` y README completo.
