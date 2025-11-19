#!/bin/bash
# Deploy Lambda functions to AWS

set -e

ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}

echo "Deploying to environment: $ENVIRONMENT"
echo "AWS Region: $AWS_REGION"

# Package Lambda functions
echo "Packaging Lambda functions..."

cd backend/agentcore/tools/schema_tools
zip -r get_schema.zip get_schema.py
aws lambda update-function-code \
  --function-name qloudx-analytics-get-schema-${ENVIRONMENT} \
  --zip-file fileb://get_schema.zip \
  --region ${AWS_REGION}

cd ../query_tools
zip -r execute_athena.zip execute_athena.py
aws lambda update-function-code \
  --function-name qloudx-analytics-execute-athena-${ENVIRONMENT} \
  --zip-file fileb://execute_athena.zip \
  --region ${AWS_REGION}

zip -r validate_sql.zip validate_sql.py
aws lambda update-function-code \
  --function-name qloudx-analytics-validate-sql-${ENVIRONMENT} \
  --zip-file fileb://validate_sql.zip \
  --region ${AWS_REGION}

echo "Deployment complete!"
