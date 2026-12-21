# ADR-0004: EKS Pod Identity & AL2023 over Legacy IRSA/AL2

Use `eks-pod-identity-agent` + `AL2023_x86_64_STANDARD` and `authentication_mode = "API"` instead of OIDC IRSA boilerplate and legacy `aws-auth` ConfigMaps.
