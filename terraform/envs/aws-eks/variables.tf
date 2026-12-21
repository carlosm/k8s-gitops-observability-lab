variable "aws_region" {
  type    = string
  default = "eu-west-1"
}

variable "cluster_name" {
  type    = string
  default = "gitops-obs-lab"
}

variable "target_revision" {
  type    = string
  default = "main"
}

variable "airq_image_tag" {
  type    = string
  default = "0.1.0"
}
