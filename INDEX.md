# QloudX Analytics - Navigation Index

> **Quick access to all documentation and key files**

---

## 🚀 Getting Started (Start Here!)

| Document | Description | Time Required |
|----------|-------------|---------------|
| [README.md](README.md) | Project overview and features | 5 min read |
| [QUICKSTART.md](QUICKSTART.md) | Deploy in 30 minutes | 30 min |
| [SETUP_COMPLETE.md](SETUP_COMPLETE.md) | What was created | 5 min read |

---

## 📚 Documentation

### Core Documentation
- [Architecture Overview](docs/architecture/README.md) - System design, data flow, security
- [Deployment Guide](docs/deployment/README.md) - Step-by-step deployment instructions
- [Project Structure](PROJECT_STRUCTURE.md) - Complete directory tree
- [Files Created](FILES_CREATED.md) - List of all generated files

### Technical Specifications
- [AWS Serverless Architecture](QloudX_Analytics_AWS_Serverless_Architecture.md) - Detailed architecture document

---

## 🤖 AgentCore Configuration

### Orchestrator Agent (Claude 3.5 Haiku)
- [Agent Config](backend/agentcore/agents/orchestrator/agent_config.json)
- [System Prompt](backend/agentcore/agents/orchestrator/system_prompt.txt)

### SQL Generator Agent (Claude 3.7 Sonnet)
- [Agent Config](backend/agentcore/agents/sql_generator/agent_config.json)
- [System Prompt](backend/agentcore/agents/sql_generator/system_prompt.txt)

---

## 🔧 Lambda MCP Tools

### Schema Tools
- [Get Schema](backend/agentcore/tools/schema_tools/get_schema.py) - Retrieve database schema
- [Tool Spec](backend/agentcore/tools/schema_tools/tool_spec.json)

### Query Tools
- [Execute Athena](backend/agentcore/tools/query_tools/execute_athena.py) - Execute SQL queries
- [Validate SQL](backend/agentcore/tools/query_tools/validate_sql.py) - Validate SQL syntax
- [Tool Spec](backend/agentcore/tools/query_tools/tool_spec.json)

---

## 🏗️ Infrastructure (Terraform)

### Modules
- [AgentCore Module](infrastructure/terraform/modules/agentcore/main.tf) - Bedrock agents
- [Storage Module](infrastructure/terraform/modules/storage/main.tf) - S3, Glue, Athena, DynamoDB
- [Auth Module](infrastructure/terraform/modules/auth/main.tf) - Cognito authentication
- [Lambda Tools Module](infrastructure/terraform/modules/lambda-tools/main.tf) - Lambda functions

### Environments
- [Dev Environment](infrastructure/terraform/environments/dev/main.tf)
- [Variables](infrastructure/terraform/environments/dev/variables.tf)
- [Example Config](infrastructure/terraform/environments/dev/terraform.tfvars.example)

---

## 🔄 CI/CD Workflows

- [Terraform Plan](.github/workflows/terraform-plan.yml) - PR validation
- [Terraform Apply](.github/workflows/terraform-apply.yml) - Infrastructure deployment
- [Backend Deploy](.github/workflows/backend-deploy.yml) - Lambda deployment

---

## 🛠️ Shared Code

### Configuration
- [Settings](backend/shared/config/settings.py) - Application settings
- [Dev Config](config/dev.yml) - Development environment config

### Utilities
- [Logger](backend/shared/utils/logger.py) - Structured logging
- [Tenant Models](backend/shared/models/tenant.py) - Multi-tenant data models

### Dependencies
- [Requirements](backend/requirements.txt) - Python packages

---

## 📋 Quick Commands

### Deploy Infrastructure
```bash
cd infrastructure/terraform/environments/dev
terraform init
terraform apply
```

### Deploy Lambda Functions
```bash
cd backend
./scripts/deploy.sh dev
```

### Test AgentCore
```bash
aws bedrock-agent-runtime invoke-agent \
  --agent-id YOUR_AGENT_ID \
  --input-text "Show me available tables"
```

### Check Logs
```bash
aws logs tail /aws/lambda/qloudx-analytics-get-schema-dev --follow
```

---

## 🎯 Development Phases

### ✅ Phase 1: Core (Current)
- AgentCore agents configured
- Lambda MCP tools created
- Infrastructure modules ready
- CI/CD pipelines setup

### ⏳ Phase 2: Multi-Database (Next)
- Redshift connector
- RDS connector
- DynamoDB connector
- Query routing

### 📋 Phase 3: RAG Layer
- Document ingestion
- Vector embeddings
- Semantic search
- Knowledge base

### 📋 Phase 4: Frontend
- React/Vue app
- Authentication UI
- Query interface
- Admin dashboard

---

## 💰 Cost Estimates

| Environment | Monthly Cost |
|-------------|-------------|
| Development | $20-50 |
| Production (100K queries) | $800-1,500 |
| Enterprise (1M+ queries) | $5K-15K |

**Note:** AgentCore is FREE until September 2025 (preview period)

---

## 🆘 Troubleshooting

### Common Issues
1. **Bedrock Access Denied**
   - Enable Bedrock models in AWS Console
   - Check IAM permissions

2. **Terraform State Locked**
   - Run: `terraform force-unlock <LOCK_ID>`

3. **Lambda Deployment Fails**
   - Check CloudWatch logs
   - Verify IAM permissions

4. **No Data in Glue**
   - Run Glue crawler manually
   - Check S3 bucket permissions

### Get Help
- 📖 [Deployment Guide](docs/deployment/README.md) - Troubleshooting section
- 📧 Email: support@qloudx.com
- 🐛 GitHub Issues

---

## 📊 Project Statistics

- **Total Files:** 40+
- **Lines of Code:** 3,500+
- **Terraform Resources:** 30+
- **Lambda Functions:** 3
- **AgentCore Agents:** 2
- **CI/CD Pipelines:** 3
- **Documentation Pages:** 7

---

## 🎓 Learning Resources

### AWS Services Used
- [Amazon Bedrock](https://aws.amazon.com/bedrock/) - AI foundation models
- [AWS Lambda](https://aws.amazon.com/lambda/) - Serverless compute
- [Amazon Athena](https://aws.amazon.com/athena/) - Serverless SQL
- [AWS Glue](https://aws.amazon.com/glue/) - Data catalog
- [Amazon S3](https://aws.amazon.com/s3/) - Object storage
- [Amazon Cognito](https://aws.amazon.com/cognito/) - Authentication
- [Amazon DynamoDB](https://aws.amazon.com/dynamodb/) - NoSQL database

### Terraform
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform Best Practices](https://www.terraform-best-practices.com/)

### AgentCore
- [Bedrock Agents Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html)
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)

---

## ✅ Checklist Before Deployment

- [ ] AWS CLI configured
- [ ] Terraform installed (>= 1.5)
- [ ] Python 3.11+ installed
- [ ] AWS account has Bedrock access
- [ ] S3 bucket for Terraform state created
- [ ] DynamoDB table for state locking created
- [ ] terraform.tfvars configured with AWS account ID
- [ ] Reviewed cost estimates
- [ ] Read deployment guide

---

## 🎉 Success Indicators

You'll know it's working when:
- ✅ Terraform apply completes without errors
- ✅ AgentCore agents appear in Bedrock console
- ✅ Lambda functions are deployed
- ✅ S3 buckets are created
- ✅ Glue database exists
- ✅ You can invoke agents with test queries
- ✅ CloudWatch logs show activity

---

## 📞 Support Channels

| Channel | Purpose | Response Time |
|---------|---------|---------------|
| Documentation | Self-service | Immediate |
| GitHub Issues | Bug reports | 24-48 hours |
| Email | General support | 24-48 hours |
| Enterprise Support | Priority support | 4-8 hours |

---

## 🔗 Quick Links

- [AWS Console](https://console.aws.amazon.com/)
- [Bedrock Console](https://console.aws.amazon.com/bedrock/)
- [CloudWatch Logs](https://console.aws.amazon.com/cloudwatch/)
- [Terraform Registry](https://registry.terraform.io/)
- [GitHub Repository](#) - Add your repo URL

---

## 📝 Notes

- All costs are estimates based on typical usage
- AgentCore preview is FREE until September 16, 2025
- Multi-tenant isolation can be customized per tier
- Frontend is planned for Phase 4
- RAG layer is planned for Phase 3

---

**Last Updated:** January 2025  
**Version:** 1.0.0  
**Status:** ✅ Ready for Deployment

---

**Need help?** Start with [QUICKSTART.md](QUICKSTART.md) for a 30-minute guided deployment!
