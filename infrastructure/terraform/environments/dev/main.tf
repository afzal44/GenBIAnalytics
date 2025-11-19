# QloudX Analytics - Development Environment

terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "qloudx-terraform-state"
    key            = "dev/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    profile        = "wcits"  # AWS CLI profile for backend access
    # DynamoDB table for state locking
    # dynamodb_table = "qloudx-terraform-locks"
    use_lockfile   = true 
  }
}

provider "aws" {
  region  = var.aws_region
  profile = var.aws_profile

  default_tags {
    tags = {
      Project     = "QloudX Analytics"
      Environment = "dev"
      ManagedBy   = "Terraform"
    }
  }
}

locals {
  environment = "dev"
  project_name = "qloudx-analytics"
  
  common_tags = {
    Project     = "QloudX Analytics"
    Environment = local.environment
    ManagedBy   = "Terraform"
  }
}

# Storage Layer
module "storage" {
  source = "../../modules/storage"

  project_name = local.project_name
  environment  = local.environment
  tags         = local.common_tags
}

# Authentication
module "auth" {
  source = "../../modules/auth"

  project_name = local.project_name
  environment  = local.environment
  tags         = local.common_tags
}

# Lambda Tools (MCP)
module "lambda_tools" {
  source = "../../modules/lambda-tools"

  project_name        = local.project_name
  environment         = local.environment
  metadata_table_name = module.storage.metadata_table
  usage_logs_table    = module.storage.usage_logs_table
  data_lake_bucket    = module.storage.data_lake_bucket
  results_bucket      = module.storage.results_bucket
  glue_database       = module.storage.glue_database
  athena_workgroup    = module.storage.athena_workgroup
  tags                = local.common_tags
}

# AgentCore
module "agentcore" {
  source = "../../modules/agentcore"

  project_name      = local.project_name
  environment       = local.environment
  aws_region        = var.aws_region
  tool_lambda_arns  = module.lambda_tools.tool_arns
  tags              = local.common_tags
}

# Outputs
output "data_lake_bucket" {
  value = module.storage.data_lake_bucket
}

output "user_pool_id" {
  value = module.auth.user_pool_id
}

output "orchestrator_agent_id" {
  value = module.agentcore.orchestrator_agent_id
}

output "sql_generator_agent_id" {
  value = module.agentcore.sql_generator_agent_id
}
