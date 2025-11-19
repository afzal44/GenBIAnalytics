# QloudX Analytics - Serverless GenBI Platform

> Natural Language to SQL Analytics powered by AWS Bedrock AgentCore

## Overview

QloudX Analytics transforms natural language questions into SQL queries, delivering instant data insights with automated visualizations. Built entirely on AWS serverless services with AgentCore orchestration.

## Key Features

- 🤖 **AgentCore AI Orchestration**: Multi-agent system with Claude 3.5 Haiku + Claude 3.7 Sonnet
- 🔍 **Natural Language Queries**: Ask questions in plain English
- 📊 **Auto-Visualization**: Intelligent chart generation
- 🏢 **Multi-Tenant**: Support for Starter, Business, and Enterprise tiers
- 🔒 **Secure**: Cognito auth, IAM policies, encryption at rest/transit
- 💰 **Cost-Optimized**: Semantic caching, hybrid model strategy

## Architecture

```
User → API Gateway → AgentCore Runtime → Lambda MCP Tools
                           ↓
                    Athena/S3/Glue
```

## Project Structure

```
qloudx-analytics/
├── backend/              # AgentCore agents and Lambda tools
├── infrastructure/       # Terraform modules
├── frontend/            # React/Vue UI
├── docs/                # Documentation
└── config/              # Environment configs
```

## Quick Start

### Prerequisites

- AWS Account with Bedrock access
- Terraform >= 1.5
- Python 3.11+
- Node.js 18+ (for frontend)

### Setup

1. **Clone and configure**
```bash
cd infrastructure/terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your settings
```

2. **Deploy infrastructure**
```bash
terraform init
terraform plan
terraform apply
```

3. **Deploy backend**
```bash
cd backend
./scripts/deploy.sh dev
```

4. **Deploy frontend**
```bash
cd frontend
npm install
npm run build
aws s3 sync dist/ s3://your-frontend-bucket/
```

## Deployment Models

### Customer-Hosted (PaaS)
- Deploy in customer's AWS account
- Customer manages costs
- Full data sovereignty

### QloudX-Hosted (SaaS)
- Managed by QloudX
- Multi-tenant architecture
- Pay-per-use pricing

## Development Phases

- ✅ **Phase 1**: Core Athena query engine (Current)
- 🔄 **Phase 2**: Multi-database support (Redshift, RDS, DynamoDB)
- 📋 **Phase 3**: RAG for document Q&A

## Cost Estimates

- **MVP**: $330-1,280/month (FREE until Sept 2025 with AgentCore preview)
- **Growth**: $3K-16K/month
- **Enterprise**: Custom pricing

## Documentation

- [Architecture Guide](docs/architecture/README.md)
- [API Documentation](docs/api/README.md)
- [Deployment Guide](docs/deployment/README.md)
- [User Guide](docs/user-guides/README.md)

## License

Proprietary - QloudX Analytics

## Support

- Email: support@qloudx.com
- Docs: https://docs.qloudx.com
