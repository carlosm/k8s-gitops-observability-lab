variable "cluster_name" {
  type        = string
  description = "EKS cluster name"
  default     = "gitops-obs-lab"
}

variable "kubernetes_version" {
  type        = string
  description = "Kubernetes control-plane version"
  default     = "1.32"
}

variable "vpc_cidr" {
  type        = string
  description = "VPC CIDR block"
  default     = "10.20.0.0/16"
}

variable "single_nat_gateway" {
  type        = bool
  description = "Use one NAT gateway to control non-prod egress cost"
  default     = true
}

variable "ami_type" {
  type        = string
  description = "EKS managed node group AMI family (AL2023 recommended)"
  default     = "AL2023_x86_64_STANDARD"

  validation {
    condition     = contains(["AL2023_x86_64_STANDARD", "AL2023_ARM_64_STANDARD"], var.ami_type)
    error_message = "ami_type must use an AL2023 EKS managed node AMI."
  }
}

variable "instance_types" {
  type        = list(string)
  description = "EC2 instance types for the managed node group"
  default     = ["t3.medium"]
}

variable "desired_size" {
  type    = number
  default = 2
}

variable "min_size" {
  type    = number
  default = 2
}

variable "max_size" {
  type    = number
  default = 4
}

variable "endpoint_public_access" {
  type        = bool
  description = "Disable public EKS API server endpoint by default (enable with restricted CIDR if needed)"
  default     = false
}

variable "public_access_cidrs" {
  type        = list(string)
  description = "Allowed CIDRs when endpoint_public_access is enabled"
  default     = []
}
