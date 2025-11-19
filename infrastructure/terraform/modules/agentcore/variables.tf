variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "qloudx-analytics"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "orchestrator_model_id" {
  description = "Bedrock model ID for orchestrator agent"
  type        = string
  default     = "anthropic.claude-3-5-haiku-20241022-v1:0"
}

variable "sql_generator_model_id" {
  description = "Bedrock model ID for SQL generator agent"
  type        = string
  default     = "anthropic.claude-3-7-sonnet-20250219-v1:0"
}

variable "tool_lambda_arns" {
  description = "List of Lambda function ARNs for MCP tools"
  type        = list(string)
  default     = []
}

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}

variable "guardrail_id" {
  description = "Bedrock Guardrail ID (optional - will create if not provided)"
  type        = string
  default     = null
}

variable "guardrail_version" {
  description = "Bedrock Guardrail version"
  type        = string
  default     = "DRAFT"
}
