# QloudX Analytics - Project Structure

## Complete Directory Tree

```
QloudAnalyticsBI/
├── README.md                           # Project overview
├── .gitignore                          # Git ignore patterns
├── PROJECT_STRUCTURE.md                # This file
├── QloudX_Analytics_AWS_Serverless_Architecture.md  # Detailed architecture doc
│
├── .github/                            # GitHub Actions CI/CD
│   └── workflows/
│       ├── terraform-plan.yml          # PR validation
│       ├── terraform-apply.yml         # Infrastructure deployment
│       └── backend-deploy.yml          # Lambda deployment
│
├── backend/                            # Backend services
│   ├── requirements.txt                # Python dependencies
│   │
│   ├── agentcore/                      # AgentCore configuration
│   │   ├── agents/                     # Agent definitions
│   │   │   ├── orchestrator/
│   │   │   │   ├── agent_config.json   # Haiku agent config
│   │   │   │   └── system_prompt.txt   # Orchestrator instructions
│   │   │   └── sql_generator/
│   │   │       ├── agent_config.json   # Sonnet agent config
│   │   │       └── system_prompt.txt   # SQL generation instructions
│   │   │
│   │   ├── tools/                      # MCP Lambda tools
│   │   │   ├── schema_tools/
│   │   │   │   ├── get_schema.py       # Schema retrieval
│   │   │   │   └── tool_spec.json      # Tool specification
│   │   │   ├── query_tools/
│   │   │   │   ├── execute_athena.py   # Query execution
│   │   │   │   ├── validate_sql.py     # SQL validation
│   │   │   │   └── tool_spec.json
│   │   │   ├── data_tools/             # [TODO] Data operations
│   │   │   └── visualization_tools/    # [TODO] Chart generation
│   │   │
│   │   ├── memory/                     # [TODO] Memory configuration
│   │   └── gateway/                    # [TODO] MCP gateway config
│   │
│   ├── services/                       # Supporting services
│   │   ├── auth-service/               # [TODO] Authentication
│   │   ├── metadata-service/           # [TODO] Metadata management
│   │   ├── cache-service/              # [TODO] Semantic caching
│   │   └── connector-service/          # [TODO] Database connectors
│   │
│   ├── shared/                         # Shared utilities
│   │   ├── config/
│   │   │   └── settings.py             # Application settings
│   │   ├── utils/
│   │   │   └── logger.py               # Structured logging
│   │   ├── models/
│   │   │   └── tenant.py               # Tenant data models
│   │   └── middleware/                 # [TODO] Request middleware
│   │
│   ├── layers/                         # [TODO] Lambda layers
│   ├── tests/                          # [TODO] Unit tests
│   └── scripts/
│       └── deploy.sh                   # Deployment script
│
├── infrastructure/                     # Infrastructure as Code
│   ├── terraform/
│   │   ├── modules/                    # Reusable Terraform modules
│   │   │   ├── agentcore/
│   │   │   │   ├── main.tf             # AgentCore resources
│   │   │   │   └── variables.tf
│   │   │   ├── storage/
│   │   │   │   ├── main.tf             # S3, Glue, Athena, DynamoDB
│   │   │   │   └── variables.tf
│   │   │   ├── auth/
│   │   │   │   ├── main.tf             # Cognito configuration
│   │   │   │   └── variables.tf
│   │   │   ├── lambda-tools/
│   │   │   │   ├── main.tf             # Lambda MCP tools
│   │   │   │   └── variables.tf
│   │   │   ├── bedrock/                # [TODO] Bedrock KB
│   │   │   ├── networking/             # [TODO] VPC, subnets
│   │   │   ├── observability/          # [TODO] CloudWatch, X-Ray
│   │   │   └── database-connectors/    # [TODO] Phase 2
│   │   │
│   │   ├── environments/               # Environment-specific configs
│   │   │   ├── dev/
│   │   │   │   ├── main.tf             # Dev environment
│   │   │   │   ├── variables.tf
│   │   │   │   └── terraform.tfvars.example
│   │   │   ├── staging/                # [TODO] Staging
│   │   │   └── prod/                   # [TODO] Production
│   │   │
│   │   └── shared/                     # [TODO] Shared resources
│   │
│   └── scripts/                        # [TODO] Helper scripts
│
├── frontend/                           # [TODO] Web application
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   └── package.json
│
├── docs/                               # Documentation
│   ├── architecture/
│   │   └── README.md                   # Architecture overview
│   ├── api/                            # [TODO] API documentation
│   ├── deployment/
│   │   └── README.md                   # Deployment guide
│   └── user-guides/                    # [TODO] User documentation
│
└── config/                             # Environment configurations
    ├── dev.yml                         # Dev config
    ├── staging.yml                     # [TODO] Staging config
    └── prod.yml                        # [TODO] Production config
```

## Key Files Created

### Configuration Files
- ✅ `backend/agentcore/agents/orchestrator/agent_config.json` - Haiku agent
- ✅ `backend/agentcore/agents/sql_generator/agent_config.json` - Sonnet agent
- ✅ `backend/shared/config/settings.py` - Application settings
- ✅ `config/dev.yml` - Environment configuration

### Lambda MCP Tools
- ✅ `backend/agentcore/tools/schema_tools/get_schema.py`
- ✅ `backend/agentcore/tools/query_tools/execute_athena.py`
- ✅ `backend/agentcore/tools/query_tools/validate_sql.py`

### Infrastructure (Terraform)
- ✅ `infrastructure/terraform/modules/agentcore/main.tf`
- ✅ `infrastructure/terraform/modules/storage/main.tf`
- ✅ `infrastructure/terraform/modules/auth/main.tf`
- ✅ `infrastructure/terraform/modules/lambda-tools/main.tf`
- ✅ `infrastructure/terraform/environments/dev/main.tf`

### CI/CD
- ✅ `.github/workflows/terraform-plan.yml`
- ✅ `.github/workflows/terraform-apply.yml`
- ✅ `.github/workflows/backend-deploy.yml`

### Documentation
- ✅ `README.md` - Project overview
- ✅ `docs/architecture/README.md` - Architecture details
- ✅ `docs/deployment/README.md` - Deployment guide

### Utilities
- ✅ `backend/shared/utils/logger.py` - Structured logging
- ✅ `backend/shared/models/tenant.py` - Data models
- ✅ `backend/scripts/deploy.sh` - Deployment script

## Next Steps

### Phase 1: Complete Core (Weeks 1-2)
1. ✅ Project structure created
2. ⏳ Test Lambda functions locally
3. ⏳ Deploy to AWS dev environment
4. ⏳ Test AgentCore integration
5. ⏳ Upload sample data to S3
6. ⏳ Run end-to-end query test

### Phase 2: Multi-Database Support (Weeks 3-4)
1. ⏳ Create Redshift connector
2. ⏳ Create RDS connector
3. ⏳ Create DynamoDB connector
4. ⏳ Implement query routing logic
5. ⏳ Add connection management

### Phase 3: RAG Layer (Weeks 5-6)
1. ⏳ Document ingestion pipeline
2. ⏳ Vector embedding generation
3. ⏳ Bedrock Knowledge Base setup
4. ⏳ Semantic search integration

### Phase 4: Frontend (Weeks 7-8)
1. ⏳ React/Vue application
2. ⏳ Authentication flow
3. ⏳ Query interface
4. ⏳ Results visualization
5. ⏳ Admin dashboard

## Development Commands

### Local Development
```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run tests
cd backend/tests
pytest -v

# Package Lambda
cd backend/agentcore/tools/schema_tools
zip -r get_schema.zip get_schema.py
```

### Infrastructure Deployment
```bash
# Initialize Terraform
cd infrastructure/terraform/environments/dev
terraform init

# Plan changes
terraform plan

# Apply infrastructure
terraform apply
```

### Backend Deployment
```bash
# Deploy Lambda functions
cd backend
./scripts/deploy.sh dev
```

### CI/CD
```bash
# Push triggers automatic deployment
git add .
git commit -m "Update infrastructure"
git push origin main
```

## Environment Variables

Required for Lambda functions:
- `ENVIRONMENT` - dev/staging/prod
- `AWS_REGION` - us-east-1
- `METADATA_TABLE` - DynamoDB table name
- `USAGE_LOGS_TABLE` - DynamoDB table name
- `DATA_LAKE_BUCKET` - S3 bucket name
- `GLUE_DATABASE` - Glue database name
- `ATHENA_WORKGROUP` - Athena workgroup name

## Cost Estimates

### Development Environment
- AgentCore: FREE (preview until Sept 2025)
- Lambda: ~$10/month
- S3: ~$5/month
- DynamoDB: ~$5/month
- Athena: Pay per query ($5/TB)
- **Total: ~$20-50/month**

### Production (100K queries/month)
- AgentCore + Bedrock: $500-800/month
- Lambda: $50-100/month
- Storage: $100-200/month
- **Total: $650-1,100/month**

## Support

- Documentation: `docs/`
- Issues: GitHub Issues
- Email: support@qloudx.com
