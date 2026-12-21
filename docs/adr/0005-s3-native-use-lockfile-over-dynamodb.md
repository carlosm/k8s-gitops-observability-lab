# ADR-0005: S3 Native State Locking (`use_lockfile = true`)

Use Terraform's native S3 lockfile backend instead of maintaining a separate DynamoDB lock table.
