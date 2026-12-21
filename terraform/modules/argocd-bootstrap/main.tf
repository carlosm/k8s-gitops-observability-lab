resource "kubernetes_namespace_v1" "argocd" {
  metadata {
    name = "argocd"
    labels = {
      "app.kubernetes.io/managed-by" = "terraform"
    }
  }
}

resource "helm_release" "argocd" {
  name       = "argocd"
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argo-cd"
  version    = var.argocd_chart_version
  namespace  = kubernetes_namespace_v1.argocd.metadata[0].name
  wait       = true
  timeout    = 600

  values = [
    yamlencode({
      crds = {
        install = true
      }
      configs = {
        params = {
          "server.insecure" = true
        }
      }
      controller = {
        replicas = 1
      }
      repoServer = {
        replicas = 1
      }
      server = {
        replicas = 1
      }
      applicationSet = {
        enabled = false
      }
      notifications = {
        enabled = false
      }
      dex = {
        enabled = false
      }
    })
  ]
}

# Using the argocd-apps chart avoids kubernetes_manifest plan failures before CRDs exist.
resource "helm_release" "root_app" {
  name       = "gitops-root"
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argocd-apps"
  version    = var.argocd_apps_chart_version
  namespace  = kubernetes_namespace_v1.argocd.metadata[0].name
  depends_on = [helm_release.argocd]

  values = [
    yamlencode({
      applications = {
        "gitops-root" = {
          namespace = "argocd"
          project   = "default"
          source = {
            repoURL        = var.repo_url
            targetRevision = var.target_revision
            path           = "gitops/root"
            helm = {
              valueFiles = [
                "values.yaml",
                "values-${var.environment}.yaml"
              ]
              parameters = [
                {
                  name  = "repoURL"
                  value = var.repo_url
                },
                {
                  name  = "targetRevision"
                  value = var.target_revision
                },
                {
                  name  = "environment"
                  value = var.environment
                },
                {
                  name  = "airqApi.imageRepository"
                  value = var.airq_image_repository
                },
                {
                  name  = "airqApi.imageTag"
                  value = var.airq_image_tag
                },
                {
                  name  = "airqApi.imagePullPolicy"
                  value = var.airq_image_pull_policy
                },
                {
                  name  = "airqApi.faultInjectionEnabled"
                  value = tostring(var.enable_fault_injection)
                }
              ]
            }
          }
          destination = {
            server    = "https://kubernetes.default.svc"
            namespace = "argocd"
          }
          syncPolicy = {
            automated = {
              prune    = true
              selfHeal = true
            }
          }
        }
      }
    })
  ]
}
