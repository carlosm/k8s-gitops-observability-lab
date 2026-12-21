# ADR-0003: Argo CD App-of-Apps over Monolithic Terraform Helm

Terraform installs only Argo CD and `gitops-root`; workload sync waves, AppProjects, and drift reconciliation belong to GitOps.
