module "argocd_bootstrap" {
  source = "../../modules/argocd-bootstrap"

  repo_url               = var.repo_url
  target_revision        = var.target_revision
  environment            = "local"
  airq_image_repository  = "airq-api"
  airq_image_tag         = var.airq_image_tag
  airq_image_pull_policy = "Never"
  enable_fault_injection = true
}
