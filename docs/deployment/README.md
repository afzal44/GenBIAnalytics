# Deployment Guide

## Prerequisites

1. **AWS Account** with Bedrock access enabled
2. **Terraform** >= 1.5
3. **AWS CLI** configured with credentials
4. **Python** 3.11+
5. **Git** for version control

## Initial Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd QloudAnalyticsBI
```

### 2. Configure AWS Credentials

```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: us-east-1
```

### 3. Create Terraform Backend

```bash
# Create S3 bucket for Terraform state
aws s3 mb s3://qloudx-terraform-state --region us-east-1

# Create DynamoDB table for state locking
aws dynamodb create-table \
  --table-name qloudx-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

### 4. Configure Environment Variables

```bash
cd infrastructure/terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your AWS account ID
nano terraform.tfvars
```

## Deploy Infrastructure

### Development Environment

```bash
cd infrastructure/terraform/environments/dev

# Initialize Terraform
terraform init

# Review plan
terraform plan

# Apply infrastructure
terraform apply
```

### Staging/Production

```bash
cd infrastructure/terraform/environments/staging  # or prod
terraform init
terraform plan
terraform apply
```

## Deploy Backend Lambda Functions

```bash
cd backend
chmod +x scripts/deploy.sh
./scripts/deploy.sh dev  # or staging, prod
```

## Verify Deployment

```bash
# Check AgentCore agents
aws bedrock-agent list-agents --region us-east-1

# Check Lambda functions
aws lambda list-functions --region us-east-1 | grep qloudx

# Check S3 buckets
aws s3 ls | grep qloudx

# Check DynamoDB tables
aws dynamodb list-tables | grep qloudx
```

## Post-Deployment Configuration

### 1. Create Test Tenant

```python
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('qloudx-metadata-cache-dev')

table.put_item(Item={
    'tenant_id': 'test-tenant-001',
    'tenant_name': 'Test Company',
    'tier': 'starter',
    'isolation_model': 'pool',
    's3_path': 's3://qloudx-analytics-data-lake-dev/tenants/test-tenant-001/',
    'athena_workgroup': 'shared-workgroup-dev',
    'quotas': {
        'max_queries_per_day': 100,
        'max_data_scan_gb': 10
    }
})
```

### 2. Upload Sample Data

```bash
# Upload sample Parquet file
aws s3 cp sample-data.parquet \
  s3://qloudx-analytics-data-lake-dev/tenants/test-tenant-001/sales/year=2025/month=01/

# Run Glue crawler
aws glue start-crawler --name qloudx-analytics-crawler-dev
```

### 3. Test Query Execution

Use AWS Console or CLI to invoke AgentCore with test query.

## Troubleshooting

### Terraform Errors

```bash
# Reset state if needed
terraform state list
terraform state rm <resource>

# Force unlock if locked
terraform force-unlock <lock-id>
```

### Lambda Deployment Issues

```bash
# Check Lambda logs
aws logs tail /aws/lambda/qloudx-analytics-get-schema-dev --follow

# Update function manually
aws lambda update-function-code \
  --function-name qloudx-analytics-get-schema-dev \
  --zip-file fileb://get_schema.zip
```

## Rollback

```bash
# Destroy infrastructure
cd infrastructure/terraform/environments/dev
terraform destroy

# Or rollback to previous state
terraform state pull > backup.tfstate
terraform state push previous.tfstate
```

## CI/CD with GitHub Actions

Push to `main` branch triggers automatic deployment:

```bash
git add .
git commit -m "Deploy infrastructure"
git push origin main
```

Monitor deployment in GitHub Actions tab.
