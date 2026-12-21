mock_provider "helm" {}
mock_provider "kubernetes" {}

run "valid_local_bootstrap_plan" {
  command = plan

  variables {
    environment            = "local"
    target_revision        = "abc1234"
    airq_image_repository  = "airq-api"
    airq_image_tag         = "abc1234"
    airq_image_pull_policy = "Never"
    enable_fault_injection = true
  }

  assert {
    condition     = kubernetes_namespace_v1.argocd.metadata[0].name == "argocd"
    error_message = "Argo CD must be installed into the 'argocd' namespace."
  }

  assert {
    condition     = helm_release.root_app.name == "gitops-root"
    error_message = "Root app Helm release name must be 'gitops-root'."
  }
}

run "rejects_invalid_environment" {
  command = plan

  variables {
    environment = "staging"
  }

  expect_failures = [
    var.environment
  ]
}
