# Pre-Deployment Checklist

Complete this checklist before running `terraform apply` to ensure a smooth deployment.

## ✅ Prerequisites

### 1. AWS CLI Configuration
- [ ] AWS CLI installed (`aws --version`)
- [ ] AWS profile configured (`aws configure --profile wcits`)
- [ ] Profile credentials valid (`aws sts get-caller-identity --profile wcits`)

### 2. IAM Permissions
- [ ] User has required permissions (see `IAM_PERMISSIONS_REQUIRED.md`)
- [ ] PowerUserAccess or equivalent attached
- [ ] Permissions propagated (wait 2-5 minutes after applying)

### 3. Terraform Setup
- [ ] Terraform installed (`terraform version` - requires >= 1.5)
- [ ] `terraform.tfvars` created from example
- [ ] AWS profile set in `terraform.tfvars` (`aws_profile = "wcits"`)
- [ ] AWS account ID correct in `terraform.tfvars`

### 4. Lambda Functions
- [ ] Lambda ZIP files created (`python backend/agentcore/tools/package_lambdas.py`)
- [ ] All 5 ZIP files exist:
  - [ ] `backend/agentcore/tools/query_tools/execute_athena.zip`
  - [ ] `backend/agentcore/tools/query_tools/validate_sql.zip`
  - [ ] `backend/agentcore/tools/schema_tools/get_schema.zip`
  - [ ] `backend/agentcore/tools/schema_tools/search_semantic_schema.zip`
  - [ ] `backend/agentcore/tools/schema_tools/enrich_schema.zip`

### 5. Backend Configuration
- [ ] S3 bucket for Terraform state exists (`qloudx-terraform-state`)
- [ ] Bucket is in correct region (`us-east-1`)
- [ ] Profile has access to state bucket

## 🔍 Verification Commands

Run these commands to verify your setup:

```bash
# 1. Check AWS CLI and profile
aws --version
aws configure list --profile wcits
aws sts get-caller-identity --profile wcits

# 2. Check Terraform
terraform version

# 3. Check Lambda ZIP files
python backend/agentcore/tools/package_lambdas.py

# 4. Verify ZIP files exist
dir backend\agentcore\tools\query_tools\*.zip
dir backend\agentcore\tools\schema_tools\*.zip

# 5. Check Terraform configuration
cd infrastructure/terraform/environments/dev
terraform init
terraform validate
```

## 📋 Deployment Steps

Once all checklist items are complete:

### Step 1: Package Lambda Functions
```bash
# From project root (E:\GenBIAnalytics)
python backend/agentcore/tools/package_lambdas.py
```

**Expected Output:**
```
============================================================
Lambda Function Packaging Script
============================================================
...
✓ Successfully packaged: 5
```

### Step 2: Navigate to Terraform Directory
```bash
cd infrastructure/terraform/environments/dev
```

### Step 3: Initialize Terraform
```bash
terraform init
```

**Expected Output:**
```
Initializing the backend...
Successfully configured the backend "s3"!
Terraform has been successfully initialized!
```

### Step 4: Validate Configuration
```bash
terraform validate
```

**Expected Output:**
```
Success! The configuration is valid.
```

### Step 5: Plan Deployment
```bash
terraform plan
```

**Review the plan carefully:**
- [ ] ~23 resources to be created
- [ ] No unexpected changes
- [ ] Resource names match expected pattern (`qloudx-analytics-*-dev`)

### Step 6: Apply Configuration
```bash
terraform apply
```

**Type `yes` when prompted**

**Expected Duration:** 5-10 minutes

## ⚠️ Common Issues and Solutions

### Issue 1: ZIP file not found
**Error:** `reading ZIP file (...): The system cannot find the file specified`

**Solution:**
```bash
python backend/agentcore/tools/package_lambdas.py
```

### Issue 2: IAM permission denied
**Error:** `User: arn:aws:iam::...:user/developer is not authorized`

**Solution:**
```bash
aws iam attach-user-policy \
  --user-name developer \
  --policy-arn arn:aws:iam::aws:policy/PowerUserAccess \
  --profile wcits
```
Wait 2-5 minutes, then retry.

### Issue 3: Profile not found
**Error:** `Error: No valid credential sources found`

**Solution:**
```bash
aws configure --profile wcits
# Enter your credentials
```

### Issue 4: Backend access denied
**Error:** `Error: Failed to get existing workspaces: AccessDenied`

**Solution:**
- Verify S3 bucket exists: `aws s3 ls s3://qloudx-terraform-state --profile wcits`
- Check bucket permissions
- Ensure profile in `main.tf` backend block matches

### Issue 5: Bedrock model not available
**Error:** `foundation model not found`

**Solution:**
- Go to AWS Console → Bedrock → Model access
- Request access to Claude 3.5 Haiku and Claude 3.7 Sonnet
- Wait for approval (usually instant)

## 🎯 Success Criteria

After successful deployment, verify:

### 1. Terraform Outputs
```bash
terraform output
```

Should show:
- `data_lake_bucket`
- `orchestrator_agent_id`
- `sql_generator_agent_id`
- `user_pool_id`

### 2. AWS Console Verification

**Bedrock Agents:**
- Navigate to: AWS Console → Bedrock → Agents
- Verify: `qloudx-analytics-orchestrator-dev` exists
- Verify: `qloudx-analytics-sql-generator-dev` exists

**Lambda Functions:**
- Navigate to: AWS Console → Lambda → Functions
- Verify 3 functions exist:
  - `qloudx-analytics-execute-athena-dev`
  - `qloudx-analytics-get-schema-dev`
  - `qloudx-analytics-validate-sql-dev`

**Cognito:**
- Navigate to: AWS Console → Cognito → User Pools
- Verify: `qloudx-analytics-users-dev` exists

**DynamoDB:**
- Navigate to: AWS Console → DynamoDB → Tables
- Verify 3 tables exist:
  - `qloudx-analytics-agent-memory-dev`
  - `qloudx-analytics-metadata-cache-dev`
  - `qloudx-analytics-usage-logs-dev`

## 📊 Post-Deployment

### 1. Save Terraform Outputs
```bash
terraform output -json > outputs.json
```

### 2. Test Basic Functionality
```bash
# Test Lambda function
aws lambda invoke \
  --function-name qloudx-analytics-get-schema-dev \
  --payload '{"database":"test"}' \
  --profile wcits \
  response.json

cat response.json
```

### 3. Set Up Monitoring
- Enable CloudWatch alarms
- Set up billing alerts
- Configure SNS notifications

### 4. Document Deployment
- Save `terraform.tfstate` securely (already in S3)
- Document any manual changes
- Update team documentation

## 🔄 Rollback Plan

If deployment fails or you need to start over:

```bash
# Destroy all resources
terraform destroy

# Or destroy specific modules
terraform destroy -target=module.lambda_tools
terraform destroy -target=module.agentcore
terraform destroy -target=module.auth
```

## 📞 Support

If you encounter issues not covered here:

1. Check `TERRAFORM_FIXES_SUMMARY.md`
2. Review `IAM_PERMISSIONS_REQUIRED.md`
3. Check AWS CloudTrail for detailed error messages
4. Enable Terraform debug logging: `export TF_LOG=DEBUG`

## 🎉 Deployment Complete!

Once all verification steps pass, your QloudX Analytics infrastructure is ready!

Next steps:
1. Upload sample data to S3 data lake
2. Create Glue tables for your data
3. Test natural language queries
4. Configure frontend application
5. Set up CI/CD pipeline

---

**Last Updated:** November 19, 2025  
**Terraform Version:** 1.13.5  
**AWS Region:** us-east-1
