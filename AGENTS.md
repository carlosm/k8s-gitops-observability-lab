# AGENTS.md — k8s-gitops-observability-lab

## Qué es este proyecto
Plataforma reproducible de Kubernetes + GitOps (Argo CD) + Terraform (kind y AWS EKS) + Observabilidad (`kube-prometheus-stack`, SLO multi-window burn-rate alerts, runbooks) cuyo propio CI demuestra de extremo a extremo que el despliegue y las alertas funcionan.

## Comandos habituales
- Tests unitarios y linters de la app (M1): `make test-app`
- Stack completo local (a partir de M3): `make up` / `make e2e` / `make down`

## Límites
- No subir secretos ni credenciales AWS; usar `.tfvars.example` y OIDC si aplica.
- No commitear sin confirmación de Carlos.
