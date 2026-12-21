variable "repo_url" {
  type        = string
  description = "GitOps repository URL"
  default     = "https://github.com/carlosm/k8s-gitops-observability-lab.git"
}

variable "target_revision" {
  type        = string
  description = "Git revision (branch, tag, or commit SHA) tracked by the root App-of-Apps"
  default     = "main"
}

variable "environment" {
  type        = string
  description = "Target environment profile (local or eks)"
  default     = "local"

  validation {
    condition     = contains(["local", "eks"], var.environment)
    error_message = "environment must be either 'local' or 'eks'."
  }
}

variable "airq_image_repository" {
  type        = string
  description = "Container image repository for airq-api"
  default     = "ghcr.io/carlosm/airq-api"
}

variable "airq_image_tag" {
  type        = string
  description = "Container image tag deployed by Argo CD"
  default     = "0.1.0"
}

variable "airq_image_pull_policy" {
  type        = string
  description = "Image pull policy for airq-api pods"
  default     = "IfNotPresent"
}

variable "enable_fault_injection" {
  type        = bool
  description = "Whether the admin fault-injection endpoint is enabled"
  default     = false
}

variable "argocd_chart_version" {
  type        = string
  description = "Upstream argo-cd Helm chart version"
  default     = "7.7.16"
}

variable "argocd_apps_chart_version" {
  type        = string
  description = "Upstream argocd-apps Helm chart version"
  default     = "2.0.2"
}
