# QloudX Analytics - Quick Start Guide

Get your serverless GenBI platform running in 30 minutes!

## Prerequisites Checklist

- [ ] AWS Account with Bedrock access
- [ ] AWS CLI installed and configured
- [ ] Terraform >= 1.5 installed
- [ ] Python 3.11+ installed
- [ ] Git installed

## Step 1: Setup AWS (5 minutes)

```bash
# Configure AWS CLI
aws configure
# Enter: Access Key ID, Secret Access Key, Region (us-east-1)

# Enable Bedrock models (one-time)
aws bedrock list-foundation-models --region us-east-1

# Create Terraform state backend
aws s3 mb s3://qloudx-terraform-state --region us-east-1

aws dynamodb create-table \
  --table-name qloudx-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

## Step 2: Configure Project (2 minutes)

```bash
# Clone repository
cd QloudAnalyticsBI

# Copy and edit Terraform variables
cd infrastructure/terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars

# Edit with your AWS account ID
nano terraform.tfvars
```

**terraform.tfvars:**
```hcl
aws_region     = "us-east-1"
aws_account_id = "YOUR_ACCOUNT_ID"  # Replace this
```

## Step 3: Deploy Infrastructure (10 minutes)

```bash
# Initialize Terraform
terraform init

# Review what will be created
terraform plan

# Deploy (takes ~8-10 minutes)
terraform apply -auto-approve
```

**What gets created:**
- ✅ 2 AgentCore agents (Orchestrator + SQL Generator)
- ✅ 3 Lambda functions (get_schema, execute_athena, validate_sql)
- ✅ S3 buckets (data lake + results)
- ✅ Glue database and crawler
- ✅ Athena workgroup
- ✅ DynamoDB tables (metadata, usage logs, memory)
- ✅ Cognito user pool

## Step 4: Deploy Lambda Functions (3 minutes)

```bash
cd ../../../../backend

# Install dependencies
pip install -r requirements.txt

# Package and deploy
chmod +x scripts/deploy.sh
./scripts/deploy.sh dev
```

## Step 5: Upload Sample Data (5 minutes)

```bash
# Get outputs from Terraform
cd ../infrastructure/terraform/environments/dev
terraform output

# Note the data_lake_bucket name
DATA_LAKE_BUCKET=$(terraform output -raw data_lake_bucket)

# Create sample data structure
aws s3 mb s3://${DATA_LAKE_BUCKET}/tenants/demo-tenant/

# Upload sample Parquet file (if you have one)
aws s3 cp sample-sales.parquet \
  s3://${DATA_LAKE_BUCKET}/tenants/demo-tenant/sales/year=2025/month=01/

# Run Glue crawler to discover schema
aws glue start-crawler --name qloudx-analytics-crawler-dev
```

## Step 6: Test the System (5 minutes)

### Option A: AWS Console

1. Go to Bedrock Console → Agents
2. Find "qloudx-orchestrator-dev"
3. Test with: "Show me all tables available"

### Option B: AWS CLI

```bash
# Get agent ID
AGENT_ID=$(terraform output -raw orchestrator_agent_id)

# Invoke agent
aws bedrock-agent-runtime invoke-agent \
  --agent-id ${AGENT_ID} \
  --agent-alias-id TSTALIASID \
  --session-id test-session-001 \
  --input-text "What tables are available?" \
  --region us-east-1
```

### Option C: Python Script

```python
import boto3
import json

# Get agent ID from Terraform output
agent_id = "YOUR_AGENT_ID"

bedrock = boto3.client('bedrock-agent-runtime', region_name='us-east-1')

response = bedrock.invoke_agent(
    agentId=agent_id,
    agentAliasId='TSTALIASID',
    sessionId='test-session-001',
    inputText='Show me the schema for sales table'
)

# Print response
for event in response['completion']:
    if 'chunk' in event:
        print(event['chunk']['bytes'].decode())
```

## Verify Everything Works

### Check Infrastructure

```bash
# List AgentCore agents
aws bedrock-agent list-agents --region us-east-1

# List Lambda functions
aws lambda list-functions --region us-east-1 | grep qloudx

# List S3 buckets
aws s3 ls | grep qloudx

# List DynamoDB tables
aws dynamodb list-tables | grep qloudx

# Check Glue database
aws glue get-database --name qloudx_analytics_dev
```

### Check Logs

```bash
# Lambda logs
aws logs tail /aws/lambda/qloudx-analytics-get-schema-dev --follow

# Glue crawler logs
aws logs tail /aws-glue/crawlers --follow
```

## Common Issues & Solutions

### Issue: Bedrock access denied
**Solution:** Enable Bedrock in your AWS account
```bash
aws bedrock list-foundation-models --region us-east-1
# If error, go to AWS Console → Bedrock → Model access → Enable models
```

### Issue: Terraform state locked
**Solution:** Force unlock
```bash
terraform force-unlock <LOCK_ID>
```

### Issue: Lambda deployment fails
**Solution:** Package dependencies correctly
```bash
cd backend/agentcore/tools/schema_tools
pip install boto3 -t .
zip -r get_schema.zip .
```

### Issue: No data in Glue catalog
**Solution:** Run crawler manually
```bash
aws glue start-crawler --name qloudx-analytics-crawler-dev

# Check status
aws glue get-crawler --name qloudx-analytics-crawler-dev
```

## Next Steps

### 1. Create Your First Tenant

```python
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('qloudx-metadata-cache-dev')

table.put_item(Item={
    'tenant_id': 'my-company',
    'tenant_name': 'My Company',
    'tier': 'starter',
    'isolation_model': 'pool',
    's3_path': 's3://YOUR_BUCKET/tenants/my-company/',
    'athena_workgroup': 'shared-workgroup-dev',
    'quotas': {
        'max_queries_per_day': 100,
        'max_data_scan_gb': 10
    }
})
```

### 2. Upload Your Data

```bash
# Upload CSV/Parquet to S3
aws s3 cp your-data.parquet \
  s3://YOUR_BUCKET/tenants/my-company/your-table/year=2025/month=01/

# Run crawler
aws glue start-crawler --name qloudx-analytics-crawler-dev
```

### 3. Query Your Data

Use AgentCore to ask natural language questions:
- "Show me total sales by region"
- "What are the top 10 products?"
- "Compare revenue year over year"

### 4. Monitor Costs

```bash
# Check usage logs
aws dynamodb scan --table-name qloudx-usage-logs-dev

# View CloudWatch metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=qloudx-analytics-get-schema-dev \
  --start-time 2025-01-01T00:00:00Z \
  --end-time 2025-01-31T23:59:59Z \
  --period 86400 \
  --statistics Sum
```

## Clean Up (When Done Testing)

```bash
# Destroy all infrastructure
cd infrastructure/terraform/environments/dev
terraform destroy -auto-approve

# Delete S3 buckets (if needed)
aws s3 rb s3://qloudx-terraform-state --force
```

## Get Help

- 📖 Full Documentation: `docs/`
- 🏗️ Architecture: `docs/architecture/README.md`
- 🚀 Deployment: `docs/deployment/README.md`
- 📋 Project Structure: `PROJECT_STRUCTURE.md`
- 📧 Support: support@qloudx.com

## Success! 🎉

You now have a fully functional serverless GenBI platform running on AWS!

**What you can do:**
- ✅ Ask natural language questions about your data
- ✅ Generate SQL automatically with AI
- ✅ Execute queries on Athena
- ✅ Track costs per tenant
- ✅ Scale to millions of queries

**Cost during preview:** ~$20-50/month (AgentCore FREE until Sept 2025)

# usefule Commands
# Show all resources currently managed by Terraform
terraform state list

# Show detailed info about all resources
terraform show

# Show detailed info about a specific resource
terraform state show <resource_address>

# Example:
terraform state show aws_s3_bucket.data_lake

# Get outputs from current deployment
terraform output

# Get specific output value
terraform output <output_name>
# Destroy Commands:
# Preview what will be destroyed (dry run)
terraform plan -destroy

# Destroy everything
terraform destroy

# Auto-approve without confirmation (use carefully!)
terraform destroy -auto-approve

# Destroy specific resource only
terraform destroy -target=aws_s3_bucket.data_lake

# Destroy multiple specific resources
terraform destroy -target=aws_s3_bucket.data_lake -target=aws_dynamodb_table.metadata_cache

