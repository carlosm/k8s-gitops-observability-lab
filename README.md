# Kubernetes GitOps & Observability Lab (`airq-api`)

[![CI](https://github.com/carlosm/k8s-gitops-observability-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/carlosm/k8s-gitops-observability-lab/actions/workflows/ci.yml)
[![E2E](https://github.com/carlosm/k8s-gitops-observability-lab/actions/workflows/e2e.yml/badge.svg)](https://github.com/carlosm/k8s-gitops-observability-lab/actions/workflows/e2e.yml)

Production-style **FastAPI service + Helm chart + Multi-Window SLO PrometheusRules + Terraform/Argo CD GitOps + Full kind E2E + AWS EKS Infrastructure-as-Code**.

Paired with [infra-pytest-observability-suite](https://github.com/carlosm/infra-pytest-observability-suite) (runtime contract & Toxiproxy resilience testing) and [agentic-ops-toolkit](https://github.com/carlosm/agentic-ops-toolkit) (guarded read-only SRE MCP server & triage evals).

## Architecture

```mermaid
flowchart LR
  TF[Terraform: argocd-bootstrap] --> ARGO[Argo CD App-of-Apps]
  ARGO --> KPS[kube-prometheus-stack]
  ARGO --> APP[airq-api Deployment + ServiceMonitor + PrometheusRule]
  APP -->|:8081 /metrics| KPS
  KPS -->|Multi-Window SLO Burn| AM[Alertmanager]
```

## Highlights & Verification

- **Bounded Cardinality Service (`app/`):** Separate `:8080` public API and `:8081` admin/metrics port, FastAPI route template normalization (`unmatched` guard), and toggleable fault injection (`POST /admin/fault`). Verified with `ruff`, `mypy --strict`, and `pytest` (>=85% coverage).
- **Helm & Kubernetes Security (`charts/airq-api/`):** Non-root user (`65532`), read-only root filesystem, `NetworkPolicy`, `PodDisruptionBudget`, `helm-unittest`, and `kubeconform` strict CRD schema validation.
- **SLO Multi-Burn-Rate Alerts & Runbooks (`docs/runbooks/`):** Tested deterministically with `promtool check rules`, `promtool test rules`, Grafana dashboard JSON lint, and `observability/contract.yaml`.
- **Automated `kind` + Argo CD E2E (`tests/e2e/`):** Every PR builds the container, boots `kind`, runs `terraform apply` for Argo CD + App-of-Apps, verifies GitOps `Synced + Healthy`, confirms live Prometheus scrape, injects synthetic 5xx faults, and asserts `AirqApiErrorBudgetFastBurn` fires into Alertmanager.
- **AWS EKS Production Path (`terraform/modules/eks-cluster/`, `terraform/envs/aws-eks/`):** AL2023 managed nodes, EKS `authentication_mode = "API"`, Pod Identity (`aws-ebs-csi-driver`), S3 native lockfile (`use_lockfile = true`), and `terraform test` mock validation in CI.

## Design Choices & Trade-offs

- **Adrs (`docs/adr/`):** [0001 Separate Admin Port](docs/adr/0001-separate-admin-port-for-metrics-and-faults.md) · [0002 Burn-Rate SLOs](docs/adr/0002-multi-window-multi-burn-rate-slo-alerts.md) · [0003 App-of-Apps](docs/adr/0003-argocd-app-of-apps-over-terraform-helm-stack.md) · [0004 EKS Pod Identity & AL2023](docs/adr/0004-eks-pod-identity-and-al2023-over-irsa.md) · [0005 S3 Lockfile](docs/adr/0005-s3-native-use-lockfile-over-dynamodb.md) · [0006 Cardinality Guard](docs/adr/0006-route-normalization-unmatched-cardinality-guard.md)
- **Non-goals & EKS Cost Control:** CI validates EKS infrastructure via `terraform test` mocks rather than spinning up paid AWS clusters on every PR (always-on EKS control plane + 2x `t3.medium` + NAT GW runs ~$140–$170/month if left active; see `single_nat_gateway = true`).
