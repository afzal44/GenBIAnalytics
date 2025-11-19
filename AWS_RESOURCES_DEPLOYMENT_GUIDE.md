# QloudX Analytics - AWS Resources Deployment Guide

## Overview

This document provides a comprehensive breakdown of all AWS resources that will be created by the Terraform deployment for the QloudX Analytics platform in the **dev** environment.

**AWS Account ID:** 565393035923  
**AWS Region:** us-east-1  
**Environment:** dev  
**Terraform Version:** 1.13.5

---

## Table of Contents

1. [AI/ML Services (AWS Bedrock)](#1-aiml-services-aws-bedrock)
2. [Authentication & Authorization (AWS Cognito)](#2-authentication--authorization-aws-cognito)
3. [Compute Services (AWS Lambda)](#3-compute-services-aws-lambda)
4. [Storage Services (S3, DynamoDB, Athena)](#4-storage-services)
5. [IAM Roles & Policies](#5-iam-roles--policies)
6. [Resource Summary](#6-resource-summary)
7. [How to Verify in AWS Console](#7-how-to-verify-in-aws-console)

---

## 1. AI/ML Services (AWS Bedrock)

### 1.1 Bedrock Guardrail
**Resource:** `aws_bedrock_guardrail.default`  
**Name:** `qloudx-analytics-guardrail-dev`

**Purpose:** Provides content safety and policy enforcement for AI agents to prevent harmful or inappropriate responses.

**Configuration:**
- **Content Filters:**
  - HATE: HIGH strength (input & output)
  - MISCONDUCT: HIGH strength (input & output)
  - SEXUAL: HIGH strength (input & output)
  - VIOLENCE: HIGH strength (input & output)
  - INSULTS: MEDIUM strength (input & output)

- **Topic Policy:**
  - Blocks financial advice topics (e.g., "How should I invest my money?", "What stocks should I buy?")

- **Messages:**
  - Blocked Input: "This request violates our content policy."
  - Blocked Output: "This response violates our content policy."

**Why:** Ensures AI agents provide safe, compliant responses and don't give unauthorized financial advice.

---

### 1.2 Orchestrator Agent
**Resource:** `aws_bedrockagent_agent.orchestrator`  
**Name:** `qloudx-analytics-orchestrator-dev`

**Purpose:** Main routing agent that classifies queries, routes them to appropriate services, and coordinates responses.

**Configuration:**
- **Foundation Model:** Claude 3.5 Haiku (anthropic.claude-3-5-haiku-20241022-v1:0)
- **Temperature:** 0.1 (low for consistent routing)
- **Top P:** 0.9
- **Session TTL:** 600 seconds (10 minutes)
- **Guardrail:** Attached to default guardrail

**Responsibilities:**
1. Classify queries by domain (sales, marketing, finance, etc.)
2. Route to SQL Generator or use cached results
3. Coordinate tool calls in optimal sequence
4. Format and present results with context
5. Enforce row-level security based on tenant_id

**Why:** Fast, efficient query routing optimized for speed with 50-80% cache hit rate expected.

---

### 1.3 SQL Generator Agent
**Resource:** `aws_bedrockagent_agent.sql_generator`  
**Name:** `qloudx-analytics-sql-generator-dev`

**Purpose:** Expert agent for translating natural language to optimized SQL queries for Athena/Presto.

**Configuration:**
- **Foundation Model:** Claude 3.7 Sonnet (anthropic.claude-3-7-sonnet-20250219-v1:0)
- **Temperature:** 0 (deterministic SQL generation)
- **Top P:** 0.95
- **Session TTL:** 900 seconds (15 minutes)
- **Guardrail:** Attached to default guardrail

**Capabilities:**
- SQL dialect expertise (Presto/Athena, Redshift, PostgreSQL, MySQL)
- Query optimization (partition pruning, column selection, join optimization)
- Semantic schema understanding via embeddings
- Self-correction from validation errors
- Pattern recognition (TOP_N, AGGREGATION, TREND, COMPARISON, FILTER)

**Why:** Generates optimized, secure SQL queries with multi-tenant isolation and partition pruning for cost efficiency.

---

## 2. Authentication & Authorization (AWS Cognito)

### 2.1 User Pool
**Resource:** `aws_cognito_user_pool.main`  
**Name:** `qloudx-analytics-users-dev`

**Purpose:** Manages user authentication, registration, and profile data.

**Configuration:**
- **Username:** Email-based authentication
- **Auto-verified:** Email addresses
- **MFA:** Optional (software token TOTP enabled)
- **Password Policy:**
  - Minimum length: 12 characters
  - Requires: uppercase, lowercase, numbers, symbols
- **Custom Attributes:**
  - `tenant_id` (String, 1-256 chars, immutable) - for multi-tenancy
  - `tier` (String, 1-50 chars, mutable) - for subscription tiers
- **Account Recovery:** Via verified email

**Why:** Secure user management with strong password policies and multi-tenant support.

---

### 2.2 User Pool Client
**Resource:** `aws_cognito_user_pool_client.web_client`  
**Name:** `qloudx-analytics-web-client-dev`

**Purpose:** Web application client for user authentication flows.

**Configuration:**
- **Auth Flows:**
  - ALLOW_USER_PASSWORD_AUTH
  - ALLOW_USER_SRP_AUTH (Secure Remote Password)
  - ALLOW_REFRESH_TOKEN_AUTH
- **Token Validity:**
  - Access Token: 1 hour
  - ID Token: 1 hour
  - Refresh Token: 30 days
- **Client Secret:** Not generated (public client)

**Why:** Enables secure web-based authentication with appropriate token lifetimes.

---

### 2.3 User Pool Domain
**Resource:** `aws_cognito_user_pool_domain.main`  
**Domain:** `qloudx-analytics-dev`

**Purpose:** Provides hosted UI domain for authentication flows.

**Full Domain:** `qloudx-analytics-dev.auth.us-east-1.amazoncognito.com`

**Why:** Enables Cognito-hosted login/signup pages without custom implementation.

---

### 2.4 Identity Pool
**Resource:** `aws_cognito_identity_pool.main`  
**Name:** `qloudx-analytics_identity_dev`

**Purpose:** Provides temporary AWS credentials for authenticated users to access AWS services.

**Configuration:**
- **Unauthenticated Access:** Disabled
- **Classic Flow:** Disabled (uses enhanced flow)
- **Server-side Token Check:** Enabled

**Why:** Allows authenticated users to directly invoke API Gateway endpoints with temporary credentials.

---

### 2.5 IAM Role for Authenticated Users
**Resource:** `aws_iam_role.authenticated`  
**Name:** `qloudx-analytics-cognito-authenticated-dev`

**Purpose:** IAM role assumed by authenticated Cognito users.

**Permissions:**
- `execute-api:Invoke` on all API Gateway endpoints

**Why:** Grants authenticated users permission to call backend APIs.

---

## 3. Compute Services (AWS Lambda)

### 3.1 Execute Athena Lambda
**Resource:** `aws_lambda_function.execute_athena`  
**Name:** `qloudx-analytics-execute-athena-dev`

**Purpose:** Executes SQL queries on Athena and returns results.

**Configuration:**
- **Runtime:** Python 3.11
- **Architecture:** ARM64 (Graviton2 - cost-effective)
- **Memory:** 1024 MB
- **Timeout:** 300 seconds (5 minutes)
- **Handler:** `execute_athena.lambda_handler`
- **Environment Variables:**
  - `ATHENA_WORKGROUP`: qloudx-analytics-shared-dev
  - `RESULTS_BUCKET`: qloudx-analytics-results-dev
  - `USAGE_LOGS_TABLE`: qloudx-analytics-usage-logs-dev

**Why:** Executes validated SQL queries and logs usage for billing/analytics.

---

### 3.2 Get Schema Lambda
**Resource:** `aws_lambda_function.get_schema`  
**Name:** `qloudx-analytics-get-schema-dev`

**Purpose:** Retrieves database schema metadata from AWS Glue Data Catalog.

**Configuration:**
- **Runtime:** Python 3.11
- **Architecture:** ARM64
- **Memory:** 512 MB
- **Timeout:** 30 seconds
- **Handler:** `get_schema.lambda_handler`
- **Environment Variables:**
  - `GLUE_DATABASE`: qloudx-analytics_analytics_dev
  - `METADATA_TABLE`: qloudx-analytics-metadata-cache-dev

**Why:** Provides schema information to SQL Generator agent for accurate query generation.

---

### 3.3 Validate SQL Lambda
**Resource:** `aws_lambda_function.validate_sql`  
**Name:** `qloudx-analytics-validate-sql-dev`

**Purpose:** Validates SQL syntax using Athena EXPLAIN before execution.

**Configuration:**
- **Runtime:** Python 3.11
- **Architecture:** ARM64
- **Memory:** 512 MB
- **Timeout:** 30 seconds
- **Handler:** `validate_sql.lambda_handler`
- **Environment Variables:**
  - `ATHENA_WORKGROUP`: qloudx-analytics-shared-dev
  - `RESULTS_BUCKET`: qloudx-analytics-results-dev

**Why:** Prevents execution of invalid SQL, saving costs and improving error handling.

---

## 4. Storage Services

### 4.1 DynamoDB Tables

#### Agent Memory Table
**Resource:** `aws_dynamodb_table.agent_memory`  
**Name:** `qloudx-analytics-agent-memory-dev`

**Purpose:** Stores agent conversation history and context for session continuity.

**Configuration:**
- **Billing Mode:** PAY_PER_REQUEST (on-demand)
- **Partition Key:** `namespace` (String)
- **Sort Key:** `timestamp` (Number)
- **TTL:** Enabled on `ttl` attribute (automatic cleanup)

**Why:** Enables agents to maintain context across conversations without fixed capacity costs.

---

#### Metadata Cache Table
**Referenced:** `qloudx-analytics-metadata-cache-dev`

**Purpose:** Caches database schema metadata to reduce Glue API calls.

**Why:** Improves performance and reduces costs for schema lookups.

---

#### Usage Logs Table
**Referenced:** `qloudx-analytics-usage-logs-dev`

**Purpose:** Tracks query execution for billing, analytics, and audit trails.

**Why:** Enables usage-based billing and provides observability into system usage.

---

### 4.2 S3 Buckets

#### Data Lake Bucket
**Referenced:** `qloudx-analytics-data-lake-dev`

**Purpose:** Stores raw and processed data in partitioned format for Athena queries.

**Why:** Central data repository with partition pruning for cost-effective queries.

---

#### Results Bucket
**Referenced:** `qloudx-analytics-results-dev`

**Purpose:** Stores Athena query results and execution metadata.

**Why:** Required by Athena for query output storage.

---

### 4.3 Athena Workgroup
**Resource:** `aws_athena_workgroup.shared`  
**Name:** `qloudx-analytics-shared-dev`

**Purpose:** Manages Athena query execution settings and resource limits.

**Why:** Provides query execution environment with cost controls and result location configuration.

---

## 5. IAM Roles & Policies

### 5.1 Agent Core Role
**Resource:** `aws_iam_role.agent_role`  
**Name:** `qloudx-analytics-agentcore-role-dev`

**Purpose:** IAM role for Bedrock agents to access AWS services.

**Trust Policy:** Allows `bedrock.amazonaws.com` to assume role

**Attached Policies:**

#### Bedrock Model Access Policy
**Policy Name:** `bedrock-model-access`

**Permissions:**
- `bedrock:InvokeModel`
- `bedrock:InvokeModelWithResponseStream`

**Resources:**
- Claude 3.5 Haiku model
- Claude 3.7 Sonnet model

**Why:** Allows agents to invoke foundation models for AI processing.

---

#### Lambda Tool Invoke Policy
**Policy Name:** `lambda-tool-invoke`

**Permissions:** (Policy details to be configured)
- Invoke Lambda functions for tool execution

**Why:** Enables agents to call Lambda tools for query execution and schema retrieval.

---

### 5.2 Lambda Tools Role
**Resource:** `aws_iam_role.lambda_tools`  
**Name:** `qloudx-analytics-lambda-tools-dev`

**Purpose:** IAM role for Lambda functions to access AWS services.

**Trust Policy:** Allows `lambda.amazonaws.com` to assume role

**Attached Policies:**

#### Tool Permissions Policy
**Policy Name:** `tool-permissions`

**Permissions:**
1. **AWS Glue:**
   - `glue:GetDatabase`
   - `glue:GetTable`
   - `glue:GetTables`
   - `glue:GetPartitions`

2. **Amazon Athena:**
   - `athena:StartQueryExecution`
   - `athena:GetQueryExecution`
   - `athena:GetQueryResults`
   - `athena:StopQueryExecution`

3. **Amazon S3:**
   - `s3:GetObject`
   - `s3:PutObject`
   - `s3:ListBucket`
   - Resources: data-lake and results buckets

4. **DynamoDB:**
   - `dynamodb:GetItem`
   - `dynamodb:PutItem`
   - `dynamodb:Query`
   - `dynamodb:Scan`
   - Resources: metadata-cache and usage-logs tables

**Why:** Provides Lambda functions with necessary permissions for query execution and data access.

---

#### AWS Lambda Basic Execution Role
**Policy ARN:** `arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole`

**Permissions:**
- CloudWatch Logs creation and writing

**Why:** Standard Lambda logging permissions.

---

## 6. Resource Summary

### By Service Category

| Service | Resource Count | Purpose |
|---------|---------------|---------|
| **AWS Bedrock** | 3 | AI agents and guardrails |
| **AWS Cognito** | 5 | User authentication and authorization |
| **AWS Lambda** | 3 | Query execution and validation |
| **DynamoDB** | 3 | Agent memory, metadata cache, usage logs |
| **S3** | 2 | Data lake and query results |
| **Athena** | 1 | Query workgroup |
| **IAM** | 6 | Roles and policies |
| **Total** | **23** | Core infrastructure resources |

---

### Cost Optimization Features

1. **ARM64 Lambda Functions:** ~20% cost savings vs x86
2. **DynamoDB On-Demand:** Pay only for actual usage
3. **Partition Pruning:** Reduces Athena scan costs
4. **Semantic Caching:** 50-80% cache hit rate reduces query costs
5. **TTL on Agent Memory:** Automatic cleanup of old data

---

## 7. How to Verify in AWS Console

### After Deployment, Check These Services:

#### 1. AWS Bedrock (us-east-1)
Navigate to: **AWS Console → Bedrock → Agents**
- Look for: `qloudx-analytics-orchestrator-dev`
- Look for: `qloudx-analytics-sql-generator-dev`

Navigate to: **AWS Console → Bedrock → Guardrails**
- Look for: `qloudx-analytics-guardrail-dev`

---

#### 2. Amazon Cognito (us-east-1)
Navigate to: **AWS Console → Cognito → User Pools**
- Look for: `qloudx-analytics-users-dev`
- Check: Custom attributes (tenant_id, tier)
- Check: App client `qloudx-analytics-web-client-dev`
- Check: Domain `qloudx-analytics-dev`

Navigate to: **AWS Console → Cognito → Identity Pools**
- Look for: `qloudx-analytics_identity_dev`

---

#### 3. AWS Lambda (us-east-1)
Navigate to: **AWS Console → Lambda → Functions**
- Look for: `qloudx-analytics-execute-athena-dev`
- Look for: `qloudx-analytics-get-schema-dev`
- Look for: `qloudx-analytics-validate-sql-dev`
- Verify: All use ARM64 architecture
- Verify: Runtime is Python 3.11

---

#### 4. DynamoDB (us-east-1)
Navigate to: **AWS Console → DynamoDB → Tables**
- Look for: `qloudx-analytics-agent-memory-dev`
- Look for: `qloudx-analytics-metadata-cache-dev`
- Look for: `qloudx-analytics-usage-logs-dev`
- Verify: Billing mode is "On-demand"

---

#### 5. Amazon S3 (us-east-1)
Navigate to: **AWS Console → S3 → Buckets**
- Look for: `qloudx-analytics-data-lake-dev`
- Look for: `qloudx-analytics-results-dev`

---

#### 6. Amazon Athena (us-east-1)
Navigate to: **AWS Console → Athena → Workgroups**
- Look for: `qloudx-analytics-shared-dev`

---

#### 7. IAM (Global)
Navigate to: **AWS Console → IAM → Roles**
- Look for: `qloudx-analytics-agentcore-role-dev`
- Look for: `qloudx-analytics-lambda-tools-dev`
- Look for: `qloudx-analytics-cognito-authenticated-dev`

---

## 8. Architecture Flow

```
User Request
    ↓
[Cognito Authentication]
    ↓
[API Gateway] (with Cognito authorizer)
    ↓
[Orchestrator Agent] (Claude 3.5 Haiku)
    ↓
    ├─→ [Semantic Cache Check] (DynamoDB)
    │   └─→ Cache Hit? → Return Results
    │
    └─→ [SQL Generator Agent] (Claude 3.7 Sonnet)
        ↓
        [Get Schema Lambda] → [Glue Data Catalog]
        ↓
        [Validate SQL Lambda] → [Athena EXPLAIN]
        ↓
        [Execute Athena Lambda] → [Athena Query]
        ↓
        [S3 Data Lake] → Query Results
        ↓
        [Log Usage] → [DynamoDB Usage Logs]
        ↓
    [Format & Return Results]
```

---

## 9. Security Features

1. **Content Guardrails:** Prevents harmful AI responses
2. **Multi-tenant Isolation:** tenant_id enforcement at query level
3. **Row-level Security:** Automatic injection of tenant filters
4. **Strong Password Policy:** 12+ chars with complexity requirements
5. **MFA Support:** Optional TOTP-based MFA
6. **Least Privilege IAM:** Minimal permissions per service
7. **SQL Injection Prevention:** Validation before execution
8. **Audit Logging:** All queries logged to DynamoDB

---

## 10. Next Steps After Deployment

1. **Verify Resources:** Use the verification steps in Section 7
2. **Create Test User:** In Cognito User Pool
3. **Upload Sample Data:** To S3 data lake bucket
4. **Create Glue Tables:** Define schema in Glue Data Catalog
5. **Test Query Flow:** Execute a test natural language query
6. **Monitor Costs:** Set up CloudWatch billing alarms
7. **Configure Alerts:** Set up CloudWatch alarms for errors

---

## Outputs

After successful deployment, Terraform will output:

- `data_lake_bucket`: S3 bucket name for data storage
- `orchestrator_agent_id`: Bedrock agent ID for orchestrator
- `sql_generator_agent_id`: Bedrock agent ID for SQL generator
- `user_pool_id`: Cognito User Pool ID for authentication

---

## Tags Applied to All Resources

```
Environment: dev
ManagedBy: Terraform
Project: QloudX Analytics
```

These tags help with:
- Cost allocation and tracking
- Resource organization
- Automated operations
- Compliance reporting

---

**Document Version:** 1.0  
**Last Updated:** November 19, 2025  
**Terraform Plan Date:** Based on plan.json analysis
