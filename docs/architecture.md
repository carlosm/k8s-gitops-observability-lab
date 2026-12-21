# Architecture

```mermaid
flowchart TB
  TF[Terraform Bootstrap] -->|Helm: argo-cd + root app| ARGO[Argo CD App-of-Apps]
  ARGO -->|Wave -2| PROJ[AppProjects: platform & apps]
  ARGO -->|Wave -1| KPS[kube-prometheus-stack]
  ARGO -->|Wave 0| PA[platform-alerts]
  ARGO -->|Wave 1| APP[airq-api Helm Chart]
  KPS -->|Scrape :8081/metrics| APP
  KPS -->|Eval SLO Rules & Route| AM[Alertmanager]
```

- **Local CI parity:** Tested on every PR in an ephemeral `kind` cluster bootstrapped by `terraform/envs/local`.
- **AWS EKS deployment path:** `terraform/envs/aws-eks` provisions VPC, API-auth EKS (`1.32`), AL2023 managed nodes, Pod Identity (`aws-ebs-csi-driver`), and S3 native lockfile state (`use_lockfile = true`).
