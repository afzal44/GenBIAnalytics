# Terraform Setup with AWS Profile

## Prerequisites

1. AWS CLI installed and configured
2. AWS profile configured with appropriate credentials

## Step 1: Configure AWS Profile

If you haven't already, configure your AWS profile:

```bash
aws configure --profile wcits
```

Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (us-east-1)
- Default output format (json)

## Step 2: Verify Profile

Check that your profile is configured correctly:

```bash
aws sts get-caller-identity --profile wcits
```

You should see your account ID and user/role information.

## Step 3: Create terraform.tfvars

Copy the example file and update with your values:

```bash
cd infrastructure/terraform/environments/dev
copy terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
aws_region     = "us-east-1"
aws_account_id = "565393035923"  # Your actual AWS account ID
aws_profile    = "wcits"         # Your AWS CLI profile name
```

## Step 4: Package Lambda Functions

Before running Terraform, package the Lambda functions:

```bash
# From project root
python backend/agentcore/tools/package_lambdas.py
```

This creates ZIP files for all Lambda functions that Terraform will deploy.

## Step 5: Initialize Terraform

```bash
cd infrastructure/terraform/environments/dev
terraform init
```

This will:
- Download required providers
- Configure the S3 backend using your profile
- Set up the workspace

## Step 6: Plan Deployment

```bash
terraform plan
```

This will show you all resources that will be created.

## Step 7: Apply Configuration

```bash
terraform apply
```

Review the plan and type `yes` to proceed.

## Alternative: Use Environment Variable

Instead of modifying terraform.tfvars, you can set the profile via environment variable:

### Windows (CMD)
```cmd
set AWS_PROFILE=wcits
terraform plan
terraform apply
```

### Windows (PowerShell)
```powershell
$env:AWS_PROFILE="wcits"
terraform plan
terraform apply
```

### Linux/Mac
```bash
export AWS_PROFILE=wcits
terraform plan
terraform apply
```

## Alternative: Command Line Override

You can also specify the profile directly in the command:

```bash
terraform plan -var="aws_profile=wcits"
terraform apply -var="aws_profile=wcits"
```

## Troubleshooting

### Profile Not Found
If you get "profile not found" error:
1. Check `~/.aws/credentials` (or `%USERPROFILE%\.aws\credentials` on Windows)
2. Verify the profile name matches exactly
3. Run `aws configure list-profiles` to see all available profiles

### Permission Denied
If you get permission errors:
1. Verify your IAM user/role has necessary permissions
2. Check if MFA is required for your account
3. Ensure the profile credentials are not expired

### Backend Access Issues
If Terraform can't access the S3 backend:
1. Verify the S3 bucket exists: `aws s3 ls s3://qloudx-terraform-state --profile wcits`
2. Check bucket permissions
3. Ensure the profile in `main.tf` backend block matches your profile

## Best Practices

1. **Never commit terraform.tfvars** - It's already in .gitignore
2. **Use different profiles for different environments** - e.g., `wcits-dev`, `wcits-prod`
3. **Enable MFA** - For production accounts, use MFA-protected profiles
4. **Rotate credentials regularly** - Update your AWS access keys periodically
5. **Use IAM roles when possible** - For CI/CD pipelines, use role assumption instead of static credentials

## Profile Configuration in Files

The profile is configured in three places:

1. **variables.tf** - Defines the `aws_profile` variable
2. **main.tf** - Uses the profile in the AWS provider block
3. **terraform.tfvars** - Sets the actual profile value

This allows you to easily switch profiles for different environments or accounts.
