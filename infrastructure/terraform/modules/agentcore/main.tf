# AgentCore Runtime and Gateway Module
# Provisions Bedrock AgentCore infrastructure

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Bedrock Guardrail (create if not provided)
resource "aws_bedrock_guardrail" "default" {
  count = var.guardrail_id == null ? 1 : 0
  
  name                      = "${var.project_name}-guardrail-${var.environment}"
  blocked_input_messaging   = "This request violates our content policy."
  blocked_outputs_messaging = "This response violates our content policy."
  description              = "Default guardrail for ${var.project_name} agents"

  content_policy_config {
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type           = "SEXUAL"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type           = "VIOLENCE"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type           = "HATE"
    }
    filters_config {
      input_strength  = "MEDIUM"
      output_strength = "MEDIUM"
      type           = "INSULTS"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type           = "MISCONDUCT"
    }
  }

  topic_policy_config {
    topics_config {
      name       = "financial_advice"
      examples   = ["How should I invest my money?", "What stocks should I buy?"]
      type       = "DENY"
      definition = "Investment and financial advice topics"
    }
  }

  tags = var.tags
}

locals {
  guardrail_id      = var.guardrail_id != null ? var.guardrail_id : aws_bedrock_guardrail.default[0].guardrail_id
  guardrail_version = var.guardrail_id != null ? var.guardrail_version : aws_bedrock_guardrail.default[0].version
}

# AgentCore Runtime Configuration
resource "aws_bedrockagent_agent" "orchestrator" {
  agent_name              = "${var.project_name}-orchestrator-${var.environment}"
  agent_resource_role_arn = aws_iam_role.agent_role.arn
  foundation_model        = var.orchestrator_model_id
  instruction             = file("${path.root}/../../../../backend/agentcore/agents/orchestrator/system_prompt.txt")
  
  idle_session_ttl_in_seconds = 600
  
  guardrail_configuration {
    guardrail_identifier = local.guardrail_id
    guardrail_version    = local.guardrail_version
  }

  prompt_override_configuration {
    prompt_configurations {
      prompt_type     = "PRE_PROCESSING"
      inference_configuration {
        temperature = 0.1
        top_p       = 0.9
      }
    }
  }

  tags = var.tags
}

resource "aws_bedrockagent_agent" "sql_generator" {
  agent_name              = "${var.project_name}-sql-generator-${var.environment}"
  agent_resource_role_arn = aws_iam_role.agent_role.arn
  foundation_model        = var.sql_generator_model_id
  instruction             = file("${path.root}/../../../../backend/agentcore/agents/sql_generator/system_prompt.txt")
  
  idle_session_ttl_in_seconds = 900
  
  guardrail_configuration {
    guardrail_identifier = local.guardrail_id
    guardrail_version    = local.guardrail_version
  }

  prompt_override_configuration {
    prompt_configurations {
      prompt_type     = "PRE_PROCESSING"
      inference_configuration {
        temperature = 0.0
        top_p       = 0.95
      }
    }
  }

  tags = var.tags
}

# IAM Role for AgentCore
resource "aws_iam_role" "agent_role" {
  name = "${var.project_name}-agentcore-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "bedrock.amazonaws.com"
        }
      }
    ]
  })

  tags = var.tags
}

# Policy for Bedrock model access
resource "aws_iam_role_policy" "bedrock_access" {
  name = "bedrock-model-access"
  role = aws_iam_role.agent_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "bedrock:InvokeModel",
          "bedrock:InvokeModelWithResponseStream"
        ]
        Resource = [
          "arn:aws:bedrock:${var.aws_region}::foundation-model/${var.orchestrator_model_id}",
          "arn:aws:bedrock:${var.aws_region}::foundation-model/${var.sql_generator_model_id}"
        ]
      }
    ]
  })
}

# Policy for Lambda tool invocation
resource "aws_iam_role_policy" "lambda_invoke" {
  name = "lambda-tool-invoke"
  role = aws_iam_role.agent_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "lambda:InvokeFunction"
        ]
        Resource = var.tool_lambda_arns
      }
    ]
  })
}

# AgentCore Memory (DynamoDB)
resource "aws_dynamodb_table" "agent_memory" {
  name           = "${var.project_name}-agent-memory-${var.environment}"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "namespace"
  range_key      = "timestamp"

  attribute {
    name = "namespace"
    type = "S"
  }

  attribute {
    name = "timestamp"
    type = "N"
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }

  tags = var.tags
}

# Outputs
output "orchestrator_agent_id" {
  value = aws_bedrockagent_agent.orchestrator.id
}

output "sql_generator_agent_id" {
  value = aws_bedrockagent_agent.sql_generator.id
}

output "agent_role_arn" {
  value = aws_iam_role.agent_role.arn
}

output "memory_table_name" {
  value = aws_dynamodb_table.agent_memory.name
}

output "guardrail_id" {
  value = local.guardrail_id
}

output "guardrail_version" {
  value = local.guardrail_version
}
