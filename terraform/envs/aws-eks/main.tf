provider "aws" {
  region = var.aws_region
}

module "eks" {
  source             = "../../modules/eks-cluster"
  cluster_name       = var.cluster_name
  single_nat_gateway = true
}

data "aws_eks_cluster_auth" "this" {
  name = module.eks.cluster_name
}

provider "kubernetes" {
  host                   = module.eks.cluster_endpoint
  cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
  token                  = data.aws_eks_cluster_auth.this.token
}

provider "helm" {
  kubernetes {
    host                   = module.eks.cluster_endpoint
    cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
    token                  = data.aws_eks_cluster_auth.this.token
  }
}

module "argocd_bootstrap" {
  source = "../../modules/argocd-bootstrap"

  environment            = "eks"
  target_revision        = var.target_revision
  airq_image_tag         = var.airq_image_tag
  airq_image_pull_policy = "IfNotPresent"
  enable_fault_injection = false
}
