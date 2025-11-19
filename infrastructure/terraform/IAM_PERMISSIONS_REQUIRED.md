# Required IAM Permissions for Terraform Deployment

## Issue
The IAM user `arn:aws:iam::565393035923:user/developer` lacks permissions to create Cognito Identity Pool.

## Required Permissions

Your IAM user or role needs the following permissions to deploy this infrastructure:

### 1. Amazon Cognito Identity Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "cognito-identity:CreateIdentityPool",
        "cognito-identity:DeleteIdentityPool",
        "cognito-identity:DescribeIdentityPool",
        "cognito-identity:UpdateIdentityPool",
        "cognito-identity:ListIdentityPools",
        "cognito-identity:SetIdentityPoolRoles",
        "cognito-identity:GetIdentityPoolRoles",
        "cognito-identity:TagResource",
        "cognito-identity:UntagResource",
        "cognito-identity:ListTagsForResource"
      ],
      "Resource": "*"
    }
  ]
}
```

### 2. Amazon Cognito User Pool Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "cognito-idp:CreateUserPool",
        "cognito-idp:DeleteUserPool",
        "cognito-idp:DescribeUserPool",
        "cognito-idp:UpdateUserPool",
        "cognito-idp:ListUserPools",
        "cognito-idp:CreateUserPoolClient",
        "cognito-idp:DeleteUserPoolClient",
        "cognito-idp:DescribeUserPoolClient",
        "cognito-idp:UpdateUserPoolClient",
        "cognito-idp:ListUserPoolClients",
        "cognito-idp:CreateUserPoolDomain",
        "cognito-idp:DeleteUserPoolDomain",
        "cognito-idp:DescribeUserPoolDomain",
        "cognito-idp:TagResource",
        "cognito-idp:UntagResource",
        "cognito-idp:ListTagsForResource"
      ],
      "Resource": "*"
    }
  ]
}
```

### 3. AWS Bedrock Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:CreateAgent",
        "bedrock:DeleteAgent",
        "bedrock:GetAgent",
        "bedrock:UpdateAgent",
        "bedrock:ListAgents",
        "bedrock:PrepareAgent",
        "bedrock:CreateGuardrail",
        "bedrock:DeleteGuardrail",
        "bedrock:GetGuardrail",
        "bedrock:UpdateGuardrail",
        "bedrock:ListGuardrails",
        "bedrock:TagResource",
        "bedrock:UntagResource",
        "bedrock:ListTagsForResource",
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "*"
    }
  ]
}
```

### 4. AWS Lambda Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "lambda:CreateFunction",
        "lambda:DeleteFunction",
        "lambda:GetFunction",
        "lambda:UpdateFunctionCode",
        "lambda:UpdateFunctionConfiguration",
        "lambda:ListFunctions",
        "lambda:PublishVersion",
        "lambda:CreateAlias",
        "lambda:DeleteAlias",
        "lambda:GetAlias",
        "lambda:UpdateAlias",
        "lambda:AddPermission",
        "lambda:RemovePermission",
        "lambda:GetPolicy",
        "lambda:TagResource",
        "lambda:UntagResource",
        "lambda:ListTags"
      ],
      "Resource": "*"
    }
  ]
}
```

### 5. DynamoDB Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:CreateTable",
        "dynamodb:DeleteTable",
        "dynamodb:DescribeTable",
        "dynamodb:UpdateTable",
        "dynamodb:ListTables",
        "dynamodb:DescribeTimeToLive",
        "dynamodb:UpdateTimeToLive",
        "dynamodb:TagResource",
        "dynamodb:UntagResource",
        "dynamodb:ListTagsOfResource"
      ],
      "Resource": "*"
    }
  ]
}
```

### 6. S3 Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:CreateBucket",
        "s3:DeleteBucket",
        "s3:ListBucket",
        "s3:GetBucketLocation",
        "s3:GetBucketVersioning",
        "s3:PutBucketVersioning",
        "s3:GetBucketTagging",
        "s3:PutBucketTagging",
        "s3:GetBucketPublicAccessBlock",
        "s3:PutBucketPublicAccessBlock",
        "s3:GetBucketPolicy",
        "s3:PutBucketPolicy",
        "s3:DeleteBucketPolicy",
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": [
        "arn:aws:s3:::qloudx-*",
        "arn:aws:s3:::qloudx-*/*"
      ]
    }
  ]
}
```

### 7. IAM Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iam:CreateRole",
        "iam:DeleteRole",
        "iam:GetRole",
        "iam:UpdateRole",
        "iam:ListRoles",
        "iam:AttachRolePolicy",
        "iam:DetachRolePolicy",
        "iam:PutRolePolicy",
        "iam:DeleteRolePolicy",
        "iam:GetRolePolicy",
        "iam:ListRolePolicies",
        "iam:ListAttachedRolePolicies",
        "iam:TagRole",
        "iam:UntagRole",
        "iam:PassRole"
      ],
      "Resource": [
        "arn:aws:iam::565393035923:role/qloudx-*"
      ]
    }
  ]
}
```

### 8. AWS Glue Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "glue:CreateDatabase",
        "glue:DeleteDatabase",
        "glue:GetDatabase",
        "glue:UpdateDatabase",
        "glue:CreateTable",
        "glue:DeleteTable",
        "glue:GetTable",
        "glue:UpdateTable",
        "glue:GetTables",
        "glue:GetPartitions",
        "glue:TagResource",
        "glue:UntagResource"
      ],
      "Resource": "*"
    }
  ]
}
```

### 9. Amazon Athena Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "athena:CreateWorkGroup",
        "athena:DeleteWorkGroup",
        "athena:GetWorkGroup",
        "athena:UpdateWorkGroup",
        "athena:ListWorkGroups",
        "athena:TagResource",
        "athena:UntagResource",
        "athena:StartQueryExecution",
        "athena:GetQueryExecution",
        "athena:GetQueryResults",
        "athena:StopQueryExecution"
      ],
      "Resource": "*"
    }
  ]
}
```

## How to Apply These Permissions

### Option 1: Attach AWS Managed Policies (Quick but Broad)
Attach these managed policies to your IAM user:
- `PowerUserAccess` (excludes IAM user/group management)
- Or `AdministratorAccess` (full access - use with caution)

### Option 2: Create Custom Policy (Recommended)
1. Go to AWS Console → IAM → Policies
2. Click "Create Policy"
3. Use JSON editor and combine all the above policies
4. Name it: `QloudXAnalyticsTerraformDeployment`
5. Attach to your `developer` user

### Option 3: Use Terraform to Create the Policy

Create a file `iam-setup.tf` in a separate directory:

```hcl
resource "aws_iam_policy" "terraform_deployment" {
  name        = "QloudXAnalyticsTerraformDeployment"
  description = "Permissions required for QloudX Analytics Terraform deployment"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      # Combine all the statements from above
    ]
  })
}

resource "aws_iam_user_policy_attachment" "developer_terraform" {
  user       = "developer"
  policy_arn = aws_iam_policy.terraform_deployment.arn
}
```

## Quick Fix Command

If you have admin access, run this AWS CLI command to attach PowerUserAccess:

```bash
aws iam attach-user-policy \
  --user-name developer \
  --policy-arn arn:aws:iam::aws:policy/PowerUserAccess \
  --profile wcits
```

## Verify Permissions

After applying permissions, verify with:

```bash
# Check Cognito Identity permissions
aws cognito-identity list-identity-pools --max-results 10 --profile wcits

# Check Bedrock permissions
aws bedrock list-agents --profile wcits

# Check Lambda permissions
aws lambda list-functions --profile wcits
```

## Security Best Practices

1. **Use Least Privilege**: Only grant permissions needed for deployment
2. **Use IAM Roles**: For CI/CD pipelines, use IAM roles instead of user credentials
3. **Enable MFA**: Require MFA for sensitive operations
4. **Audit Regularly**: Review IAM permissions quarterly
5. **Use Resource Tags**: Tag all resources for cost tracking and access control
6. **Separate Environments**: Use different AWS accounts or IAM roles for dev/staging/prod

## Troubleshooting

If you still get permission errors after applying these policies:

1. **Wait for propagation**: IAM changes can take up to 5 minutes
2. **Check SCP**: Verify no Service Control Policies (SCPs) are blocking actions
3. **Check Permission Boundaries**: Ensure no permission boundaries limit your access
4. **Review CloudTrail**: Check CloudTrail logs for detailed error messages
5. **Test individual services**: Use AWS CLI to test each service permission

## Contact

If you need help with IAM permissions, contact your AWS administrator or security team.
