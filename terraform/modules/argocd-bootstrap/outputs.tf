output "argocd_namespace" {
  value       = kubernetes_namespace_v1.argocd.metadata[0].name
  description = "Namespace where Argo CD and root Application reside"
}

output "root_application_name" {
  value       = helm_release.root_app.name
  description = "Name of the Helm release deploying the root App-of-Apps"
}
