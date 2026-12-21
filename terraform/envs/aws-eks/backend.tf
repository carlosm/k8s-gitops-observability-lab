terraform {
  # S3 native state locking introduced cleanly without DynamoDB table overhead.
  backend "s3" {
    bucket       = "replace-with-terraform-state-bucket"
    key          = "k8s-gitops-observability-lab/eks/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}
