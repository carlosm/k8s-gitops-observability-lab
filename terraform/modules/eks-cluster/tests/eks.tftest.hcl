mock_provider "aws" {}

run "valid_eks_al2023_api_auth_plan" {
  command = plan

  assert {
    condition     = aws_eks_cluster.this.access_config[0].authentication_mode == "API"
    error_message = "EKS cluster must use API authentication mode instead of aws-auth ConfigMap."
  }

  assert {
    condition     = aws_eks_node_group.default.ami_type == "AL2023_x86_64_STANDARD"
    error_message = "Managed node group must default to AL2023_x86_64_STANDARD."
  }

  assert {
    condition     = aws_eks_cluster.this.vpc_config[0].endpoint_private_access == true && aws_eks_cluster.this.vpc_config[0].endpoint_public_access == false
    error_message = "EKS control plane must default to private-only endpoint access."
  }

  assert {
    condition     = length(aws_nat_gateway.this) == 1
    error_message = "Non-production default single_nat_gateway=true should provision exactly one NAT gateway."
  }
}

run "rejects_legacy_ami_family" {
  command = plan

  variables {
    ami_type = "AL2_x86_64"
  }

  expect_failures = [
    var.ami_type
  ]
}
