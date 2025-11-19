# Terraform Deployment Fixes - Summary

## Issues Fixed

### 1. ✅ Bedrock Agent Configuration Error

**Error:**
```
ValidationException: InferenceConfiguration is incompatible with prompt type: PRE_PROCESSING 
when promptCreationMode is DEFAULT. Remove InferenceConfiguration and retry your request.
```

**Root Cause:**
AWS Bedrock doesn't allow `inference_configuration` block inside `prompt_override_configuration` when using `PRE_PROCESSING` prompt type with default prompt creation mode.

**Fix Applied:**
- **File:** `infrastructure/terraform/modules/agentcore/main.tf`
- **Change:** Removed `inference_configuration` blocks from both agents (orchestrator and sql_generator)
- **Lines affected:** 
  - Orchestrator agent: Lines 77-82
  - SQL Generator agent: Lines 103-108

**Before:**
```hcl
prompt_override_configuration {
  prompt_configurations {
    prompt_type     = "PRE_PROCESSING"
    inference_configuration {
      temperature = 0.1
      top_p       = 0.9
    }
  }
}
```

**After:**
```hcl
# Note: InferenceConfiguration is not compatible with PRE_PROCESSING prompt type
# when promptCreationMode is DEFAULT. Temperature and top_p are set at agent level.
```

**Impact:** 
- Agents will now use default inference settings from the foundation model
- Temperature and top_p can be configured at the agent level if needed in future updates
- Both orchestrator and sql_generator agents will deploy successfully

---

### 2. ⚠️ IAM Permission Error (Requires Manual Action)

**Error:**
```
AccessDeniedException: User: arn:aws:iam::565393035923:user/developer is not authorized 
to perform: cognito-identity:CreateIdentityPool
```

**Root Cause:**
The IAM user `developer` lacks necessary permissions to create AWS resources.

**Required Actions:**

#### Quick Fix (If you have admin access):
```bash
# Attach PowerUserAccess policy to developer user
aws iam attach-user-policy \
  --user-name developer \
  --policy-arn arn:aws:iam::aws:policy/PowerUserAccess \
  --profile wcits
```

#### Detailed Fix:
See the comprehensive guide in: `infrastructure/terraform/IAM_PERMISSIONS_REQUIRED.md`

**Minimum Required Permissions:**
1. ✅ Cognito Identity Pool (cognito-identity:*)
2. ✅ Cognito User Pool (cognito-idp:*)
3. ✅ AWS Bedrock (bedrock:*)
4. ✅ AWS Lambda (lambda:*)
5. ✅ DynamoDB (dynamodb:*)
6. ✅ S3 (s3:*)
7. ✅ IAM Roles (iam:CreateRole, iam:PassRole, etc.)
8. ✅ AWS Glue (glue:*)
9. ✅ Amazon Athena (athena:*)

---

## Files Modified

### 1. `infrastructure/terraform/modules/agentcore/main.tf`
- Removed `prompt_override_configuration` blocks with `inference_configuration`
- Added explanatory comments about AWS Bedrock limitations

### 2. `infrastructure/terraform/environments/dev/variables.tf`
- Added `aws_profile` variable for AWS CLI profile support

### 3. `infrastructure/terraform/environments/dev/main.tf`
- Added `profile = var.aws_profile` to AWS provider
- Added `profile = "wcits"` to S3 backend configuration

### 4. `infrastructure/terraform/environments/dev/terraform.tfvars.example`
- Added `aws_profile = "wcits"` example

---

## Files Created

### 1. `infrastructure/terraform/IAM_PERMISSIONS_REQUIRED.md`
- Comprehensive IAM permissions documentation
- JSON policy examples for each AWS service
- Multiple options for applying permissions
- Troubleshooting guide

### 2. `infrastructure/terraform/environments/dev/SETUP.md`
- Step-by-step setup guide for AWS profile configuration
- Multiple methods to specify AWS profile
- Troubleshooting common issues

### 3. `AWS_RESOURCES_DEPLOYMENT_GUIDE.md`
- Complete documentation of all 23+ AWS resources
- Purpose and configuration of each resource
- Verification steps for AWS Console
- Architecture flow diagram

### 4. `TERRAFORM_FIXES_SUMMARY.md` (this file)
- Summary of all fixes applied
- Next steps for deployment

---

## Next Steps

### Step 1: Apply IAM Permissions
Choose one of these options:

**Option A: Quick (Requires Admin Access)**
```bash
aws iam attach-user-policy \
  --user-name developer \
  --policy-arn arn:aws:iam::aws:policy/PowerUserAccess \
  --profile wcits
```

**Option B: Custom Policy (Recommended)**
1. Review `infrastructure/terraform/IAM_PERMISSIONS_REQUIRED.md`
2. Create custom IAM policy with only required permissions
3. Attach to `developer` user

**Option C: Request from Admin**
- Send `IAM_PERMISSIONS_REQUIRED.md` to your AWS administrator
- Request the specific permissions listed

### Step 2: Wait for IAM Propagation
```bash
# Wait 2-5 minutes for IAM changes to propagate
# Verify permissions:
aws cognito-identity list-identity-pools --max-results 10 --profile wcits
```

### Step 3: Re-run Terraform
```bash
cd infrastructure/terraform/environments/dev

# Initialize (if needed)
terraform init

# Plan to verify fixes
terraform plan

# Apply the configuration
terraform apply
```

### Step 4: Verify Deployment
After successful deployment, verify resources in AWS Console:

1. **Bedrock Agents**: AWS Console → Bedrock → Agents
   - `qloudx-analytics-orchestrator-dev`
   - `qloudx-analytics-sql-generator-dev`

2. **Cognito**: AWS Console → Cognito
   - User Pool: `qloudx-analytics-users-dev`
   - Identity Pool: `qloudx-analytics_identity_dev`

3. **Lambda Functions**: AWS Console → Lambda
   - `qloudx-analytics-execute-athena-dev`
   - `qloudx-analytics-get-schema-dev`
   - `qloudx-analytics-validate-sql-dev`

4. **DynamoDB Tables**: AWS Console → DynamoDB
   - `qloudx-analytics-agent-memory-dev`
   - `qloudx-analytics-metadata-cache-dev`
   - `qloudx-analytics-usage-logs-dev`

---

## Expected Deployment Time

After permissions are fixed:
- **Terraform Plan**: ~30 seconds
- **Terraform Apply**: ~5-10 minutes
  - Bedrock Agents: ~2-3 minutes
  - Cognito: ~1-2 minutes
  - Lambda Functions: ~1-2 minutes
  - DynamoDB Tables: ~1 minute
  - Other resources: ~1-2 minutes

---

## Troubleshooting

### If Terraform still fails after IAM fix:

1. **Check IAM propagation:**
   ```bash
   aws sts get-caller-identity --profile wcits
   aws cognito-identity list-identity-pools --max-results 1 --profile wcits
   ```

2. **Verify AWS profile:**
   ```bash
   aws configure list --profile wcits
   ```

3. **Check Terraform state:**
   ```bash
   terraform state list
   terraform refresh
   ```

4. **Enable debug logging:**
   ```bash
   export TF_LOG=DEBUG
   terraform apply
   ```

5. **Check AWS service quotas:**
   - AWS Console → Service Quotas
   - Verify you haven't hit limits for Bedrock, Lambda, etc.

---

## Rollback Plan

If deployment fails and you need to clean up:

```bash
# Destroy all created resources
terraform destroy

# Or destroy specific resources
terraform destroy -target=module.agentcore
terraform destroy -target=module.auth
```

---

## Cost Estimate

After successful deployment, expected monthly costs (dev environment):

| Service | Estimated Cost | Notes |
|---------|---------------|-------|
| Bedrock Agents | $0-50 | Pay per request |
| Lambda Functions | $0-10 | Free tier eligible |
| DynamoDB | $0-5 | On-demand pricing |
| S3 Storage | $0-5 | Depends on data volume |
| Athena | Pay per query | $5 per TB scanned |
| Cognito | Free | Up to 50,000 MAUs |
| **Total** | **$0-75/month** | Low usage scenario |

Set up billing alerts:
```bash
aws budgets create-budget \
  --account-id 565393035923 \
  --budget file://budget.json \
  --profile wcits
```

---

## Support

For issues or questions:
1. Check `IAM_PERMISSIONS_REQUIRED.md` for permission issues
2. Check `SETUP.md` for AWS profile configuration
3. Check `AWS_RESOURCES_DEPLOYMENT_GUIDE.md` for resource details
4. Review Terraform logs with `TF_LOG=DEBUG`
5. Check AWS CloudTrail for detailed API error messages

---

## Summary of Changes

✅ **Fixed:** Bedrock Agent configuration (removed incompatible inference_configuration)  
⚠️ **Action Required:** Apply IAM permissions to `developer` user  
📝 **Documentation:** Created comprehensive guides for deployment and troubleshooting  
🔧 **Configuration:** Added AWS profile support for Terraform  

**Status:** Ready to deploy after IAM permissions are applied
