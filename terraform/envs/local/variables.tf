variable "repo_url" {
  type    = string
  default = "https://github.com/carlosm/k8s-gitops-observability-lab.git"
}

variable "target_revision" {
  type    = string
  default = "main"
}

variable "airq_image_tag" {
  type    = string
  default = "local"
}
