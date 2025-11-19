# QloudX Analytics - Complete Deployment & Testing Guide

## 🚀 Quick Deployment (30 minutes)

### Prerequisites
```bash
# Check prerequisites
aws --version          # AWS CLI v2
terraform --version    # >= 1.5
python --version       # >= 3.11
node --version         # >= 18
```

### 1. Configure AWS (5 minutes)
```bash
# Configure AWS CLI
aws configure
# Enter: Access Key ID, Secret Access Key, Region (us-east-1)

# Enable Bedrock models (one-time setup)
aws bedrock list-foundation-models --region us-east-1

# If error, go to AWS Console → Bedrock → Model access → Enable Claude models
```

### 2. Deploy Infrastructure (10 minutes)
```bash
# Navigate to Terraform
cd infrastructure/terraform/environments/dev

# Configure variables
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your AWS account ID

# Deploy
terraform init
terraform plan
terraform apply -auto-approve
```

**What gets created:**
- ✅ 2 AgentCore agents (Orchestrator + SQL Generator)
- ✅ 3 Lambda functions (schema, query, validation tools)
- ✅ S3 buckets (data lake + results)
- ✅ Glue database and crawler
- ✅ Athena workgroup
- ✅ DynamoDB tables (metadata, logs, memory)
- ✅ Cognito user pool

### 3. Deploy Backend (5 minutes)
```bash
# Navigate to backend
cd ../../../../backend

# Install dependencies
pip install -r requirements.txt

# Deploy Lambda functions
chmod +x scripts/deploy.sh
./scripts/deploy.sh dev us-east-1
```

### 4. Setup Sample Data (5 minutes)
```bash
# Run sample data upload script
python ../upload_sample_data.py

# Wait for Glue crawler to complete (2-3 minutes)
aws glue get-crawler --name qloudx-analytics-crawler-dev
```

### 5. Deploy Frontend (5 minutes)
```bash
# Navigate to frontend
cd ../frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with API Gateway URL from Terraform output

# Build and deploy
npm run build

# Get frontend bucket from Terraform
cd ../infrastructure/terraform/environments/dev
FRONTEND_BUCKET=$(terraform output -raw frontend_bucket)

# Deploy to S3
aws s3 sync ../../../frontend/dist/ s3://${FRONTEND_BUCKET}/
```

## 🧪 Testing Guide

### 1. Run Deployment Tests
```bash
# Test all infrastructure components
python test_deployment.py
```

**Expected output:**
```
🚀 QloudX Analytics Deployment Test

📋 Testing AgentCore Agents...
✅ Found 2 QloudX agents:
  - qloudx-orchestrator-dev (AGENT123)
  - qloudx-sql-generator-dev (AGENT456)

📋 Testing Lambda Functions...
✅ Lambda function: qloudx-analytics-get-schema-dev
✅ Lambda function: qloudx-analytics-execute-athena-dev
✅ Lambda function: qloudx-analytics-validate-sql-dev

📋 Testing S3 Buckets...
✅ Found 3 QloudX S3 buckets:
  - qloudx-data-lake-dev
  - qloudx-query-results-dev
  - qloudx-frontend-dev

📋 Testing DynamoDB Tables...
✅ DynamoDB table: qloudx-metadata-cache-dev
✅ DynamoDB table: qloudx-usage-logs-dev
✅ DynamoDB table: qloudx-memory-dev

📋 Testing Agent Invocation...
✅ Agent invocation successful

🎯 5/5 tests passed
🎉 All tests passed! Deployment successful!
```

### 2. Test Frontend APIs
```bash
# Install axios for testing
cd frontend
npm install axios

# Run API tests
node ../test_frontend.js
```

### 3. Manual Testing

#### Test AgentCore via AWS Console
1. Go to **Bedrock Console → Agents**
2. Find **qloudx-orchestrator-dev**
3. Click **Test**
4. Try these queries:
   - "What tables are available?"
   - "Show me the schema for sales table"
   - "What is the total sales by region?"

#### Test via AWS CLI
```bash
# Get agent ID
cd infrastructure/terraform/environments/dev
AGENT_ID=$(terraform output -raw orchestrator_agent_id)

# Test query
aws bedrock-agent-runtime invoke-agent \
  --agent-id ${AGENT_ID} \
  --agent-alias-id TSTALIASID \
  --session-id test-session-001 \
  --input-text "Show me total sales by region" \
  --region us-east-1
```

#### Test via Python
```python
import boto3

# Get agent ID from Terraform output
agent_id = "YOUR_AGENT_ID"

bedrock = boto3.client('bedrock-agent-runtime', region_name='us-east-1')

response = bedrock.invoke_agent(
    agentId=agent_id,
    agentAliasId='TSTALIASID',
    sessionId='test-session-001',
    inputText='Show me the top 5 products by sales'
)

# Print response
for event in response['completion']:
    if 'chunk' in event:
        print(event['chunk']['bytes'].decode())
```

### 4. Verify Data Pipeline

#### Check Glue Catalog
```bash
# List databases
aws glue get-databases

# List tables
aws glue get-tables --database-name qloudx_analytics_dev

# Get table schema
aws glue get-table --database-name qloudx_analytics_dev --name sales
```

#### Check Athena
```bash
# List workgroups
aws athena list-work-groups

# Run test query
aws athena start-query-execution \
  --query-string "SELECT region, SUM(total_amount) as total_sales FROM sales GROUP BY region" \
  --work-group shared-workgroup-dev \
  --result-configuration OutputLocation=s3://qloudx-query-results-dev/
```

### 5. Monitor Costs and Usage

#### Check DynamoDB Usage Logs
```bash
aws dynamodb scan --table-name qloudx-usage-logs-dev --max-items 10
```

#### Check CloudWatch Metrics
```bash
# Lambda invocations
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=qloudx-analytics-get-schema-dev \
  --start-time 2025-01-01T00:00:00Z \
  --end-time 2025-01-31T23:59:59Z \
  --period 86400 \
  --statistics Sum

# Bedrock usage
aws cloudwatch get-metric-statistics \
  --namespace AWS/Bedrock \
  --metric-name InvocationsCount \
  --start-time 2025-01-01T00:00:00Z \
  --end-time 2025-01-31T23:59:59Z \
  --period 86400 \
  --statistics Sum
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Bedrock Access Denied
```bash
# Check model access
aws bedrock list-foundation-models --region us-east-1

# If error, enable models in console:
# AWS Console → Bedrock → Model access → Request access
```

#### 2. Terraform State Locked
```bash
# Force unlock (use lock ID from error message)
terraform force-unlock <LOCK_ID>
```

#### 3. Lambda Deployment Fails
```bash
# Check function exists
aws lambda get-function --function-name qloudx-analytics-get-schema-dev

# Redeploy manually
cd backend/agentcore/tools/schema_tools
zip -r get_schema.zip get_schema.py
aws lambda update-function-code \
  --function-name qloudx-analytics-get-schema-dev \
  --zip-file fileb://get_schema.zip
```

#### 4. No Data in Glue Catalog
```bash
# Check crawler status
aws glue get-crawler --name qloudx-analytics-crawler-dev

# Run crawler manually
aws glue start-crawler --name qloudx-analytics-crawler-dev

# Check S3 data exists
aws s3 ls s3://qloudx-data-lake-dev/tenants/demo-tenant/ --recursive
```

#### 5. Agent Not Responding
```bash
# Check agent status
aws bedrock-agent get-agent --agent-id YOUR_AGENT_ID

# Check CloudWatch logs
aws logs tail /aws/lambda/qloudx-analytics-get-schema-dev --follow
```

### Debug Commands

```bash
# Check all resources
aws bedrock-agent list-agents
aws lambda list-functions | grep qloudx
aws s3 ls | grep qloudx
aws dynamodb list-tables | grep qloudx
aws glue get-databases

# Check logs
aws logs describe-log-groups | grep qloudx
aws logs tail /aws/lambda/qloudx-analytics-get-schema-dev --since 1h

# Check costs
aws ce get-cost-and-usage \
  --time-period Start=2025-01-01,End=2025-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=DIMENSION,Key=SERVICE
```

## 🎯 Success Criteria

Your deployment is successful when:

- ✅ All 5 deployment tests pass
- ✅ AgentCore agents respond to queries
- ✅ Sample data appears in Glue catalog
- ✅ Athena queries execute successfully
- ✅ Frontend loads without errors
- ✅ API endpoints return valid responses

## 🚀 Next Steps

### 1. Add Your Own Data
```bash
# Upload your data to S3
aws s3 cp your-data.parquet s3://qloudx-data-lake-dev/tenants/your-company/your-table/

# Run crawler
aws glue start-crawler --name qloudx-analytics-crawler-dev
```

### 2. Create Additional Tenants
```python
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('qloudx-metadata-cache-dev')

table.put_item(Item={
    'tenant_id': 'your-company',
    'tenant_name': 'Your Company',
    'tier': 'business',
    's3_path': 's3://qloudx-data-lake-dev/tenants/your-company/',
    'quotas': {
        'max_queries_per_day': 1000,
        'max_data_scan_gb': 100
    }
})
```

### 3. Monitor and Scale
- Set up CloudWatch alarms
- Monitor costs in AWS Cost Explorer
- Scale Lambda concurrency as needed
- Add more data sources (RDS, Redshift)

## 🧹 Cleanup (When Done)

```bash
# Destroy all resources
cd infrastructure/terraform/environments/dev
terraform destroy -auto-approve

# Delete S3 buckets if needed
aws s3 rb s3://qloudx-data-lake-dev --force
aws s3 rb s3://qloudx-query-results-dev --force
aws s3 rb s3://qloudx-frontend-dev --force
```

## 📞 Support

- 📖 Documentation: `docs/`
- 🏗️ Architecture: `docs/architecture/README.md`
- 📧 Support: support@qloudx.com
- 💬 Issues: Create GitHub issue

---

**🎉 Congratulations!** You now have a fully functional serverless GenBI platform that can:
- Convert natural language to SQL
- Execute queries on AWS Athena
- Generate visualizations automatically
- Scale to millions of queries
- Track costs per tenant

**Current cost:** ~$20-50/month (AgentCore FREE until Sept 2025)