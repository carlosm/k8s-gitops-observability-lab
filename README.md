# k8s-gitops-observability-lab

Reproducible Kubernetes + GitOps (Argo CD) + Terraform (`kind` & AWS EKS) + Observability platform (`kube-prometheus-stack`, SLO burn-rate alerts, runbooks) whose CI proves deployment and alerting end-to-end.

## Roadmap
- [x] **M1:** `airq-api` FastAPI service (public `:8080`, admin/metrics `:8081`), low-cardinality Prometheus RED metrics, controlled fault injection, `pytest`/`ruff`/`mypy` CI, hardened `Dockerfile`.
- [ ] **M2:** Helm chart `charts/airq-api`, `helm-unittest`, `kubeconform`, SLO PrometheusRules + `promtool test rules`, Grafana dashboard, runbooks.
- [ ] **M3:** Local `kind` + Terraform `argocd-bootstrap` + Argo CD App-of-Apps + `kube-prometheus-stack`.
- [ ] **M4:** End-to-end alert firing test (`e2e.yml`) through Argo CD.
- [ ] **M5:** AWS `eks-cluster` Terraform module + `terraform test` + ADRs.
