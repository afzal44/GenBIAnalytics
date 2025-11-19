# Architecture Documentation

## System Overview

QloudX Analytics is a serverless GenBI platform built on AWS, using Bedrock AgentCore for AI orchestration.

## Core Components

### 1. AgentCore Layer

**Orchestrator Agent (Claude 3.5 Haiku)**
- Fast query classification
- Tool routing and selection
- Response formatting
- Cost: ~$0.80 per 1M tokens

**SQL Generator Agent (Claude 3.7 Sonnet)**
- Complex SQL generation
- Schema understanding
- Query optimization
- Cost: ~$3.00 per 1M tokens

### 2. Lambda MCP Tools

**Schema Tools**
- `get_schema`: Retrieve table metadata from Glue/DynamoDB
- Input: tenant_id, database, tables
- Output: Enriched schema with column types, samples

**Query Tools**
- `validate_sql`: Validate SQL using Athena EXPLAIN
- `execute_athena`: Execute queries with cost tracking
- Input: tenant_id, sql, workgroup
- Output: Results, metrics, cost

**Data Tools**
- `get_metadata`: Fetch business context
- `get_sample_data`: Retrieve sample rows

**Visualization Tools**
- `generate_chart`: Auto-generate charts from results

### 3. Storage Layer

**S3 Data Lake**
```
s3://qloudx-data-lake/
├── tenants/
│   ├── tenant_123/
│   │   ├── raw/
│   │   ├── processed/
│   │   └── results/
```

**Glue Data Catalog**
- Centralized metadata
- Schema versioning
- Partition management

**Athena**
- Serverless SQL execution
- $5 per TB scanned
- Result caching (24h)

**DynamoDB**
- Metadata cache (hot storage)
- Usage logs (cost tracking)
- Agent memory (context)

### 4. Authentication

**Cognito User Pool**
- Email/password + MFA
- Social login (Google, Microsoft)
- SAML 2.0 for enterprise

**Custom Attributes**
- tenant_id
- tier (starter/business/enterprise)
- permissions

### 5. Multi-Tenant Isolation

**Pool Model (Starter)**
- Shared resources
- Row-level security
- Cost: $5-15/tenant

**Bridge Model (Business)**
- Dedicated S3 paths
- Shared compute
- Cost: $30-80/tenant

**Silo Model (Enterprise)**
- Fully isolated
- Dedicated workgroups
- Cost: $500-3K/tenant

## Data Flow

```
User Query
    ↓
API Gateway (JWT validation)
    ↓
AgentCore Orchestrator
    ↓
├─→ Check semantic cache (MemoryDB)
├─→ Get schema (Lambda → DynamoDB/Glue)
├─→ Route to SQL Generator Agent
│       ↓
│   Generate SQL
│       ↓
│   Validate SQL (Lambda → Athena EXPLAIN)
│       ↓
│   Execute Query (Lambda → Athena)
│       ↓
│   Log usage (DynamoDB)
    ↓
Format response
    ↓
Generate visualization
    ↓
Return to user
```

## Security Architecture

### Network Security
- VPC endpoints for AWS services
- Private subnets for Lambda
- WAF rules on API Gateway

### Data Security
- Encryption at rest (S3, DynamoDB)
- Encryption in transit (TLS 1.2+)
- KMS for key management

### Access Control
- IAM least privilege policies
- Cognito for user auth
- Resource-based policies
- Row-level security in queries

### Audit & Compliance
- CloudTrail for API logging
- CloudWatch for application logs
- X-Ray for distributed tracing
- Cost tracking per tenant

## Scalability

### Horizontal Scaling
- Lambda auto-scales to 1000 concurrent
- AgentCore sessions isolated per user
- DynamoDB on-demand scaling
- S3 unlimited storage

### Performance Optimization
- Semantic caching (50-80% hit rate)
- Metadata caching (DynamoDB)
- Athena result caching (24h)
- Parquet columnar format

### Cost Optimization
- Hybrid model strategy (Haiku + Sonnet)
- Partition pruning (70-90% savings)
- Lifecycle policies (Glacier after 90d)
- Reserved capacity for predictable loads

## Disaster Recovery

### Backup Strategy
- S3 versioning enabled
- DynamoDB point-in-time recovery
- Terraform state in S3
- Daily Glue crawler backups

### High Availability
- Multi-AZ deployment (automatic)
- S3 11 9's durability
- DynamoDB 99.99% availability
- Lambda fault tolerance

### Recovery Procedures
- RTO: < 1 hour
- RPO: < 15 minutes
- Automated failover
- Cross-region replication (optional)

## Monitoring & Observability

### Metrics
- Request count, latency, errors
- Token usage per agent
- Data scanned per query
- Cache hit rates
- Cost per tenant

### Logging
- Structured JSON logs
- CloudWatch Logs Insights
- 30-day retention
- PII-safe patterns

### Tracing
- X-Ray distributed tracing
- Agent reasoning visualization
- Tool execution timing
- 10% sampling for cost

### Alerting
- Error rate thresholds
- Cost anomaly detection
- Quota violations
- System health checks
