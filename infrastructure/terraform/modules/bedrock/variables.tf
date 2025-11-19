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

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}

variable "burst_limit" {
  description = "API Gateway burst limit for rate limiting"
  type        = number
  default     = 100
}

variable "rate_limit" {
  description = "API Gateway rate limit (requests per second)"
  type        = number
  default     = 50
}

variable "monthly_quota" {
  description = "Monthly API request quota"
  type        = number
  default     = 100000
}

variable "token_usage_threshold" {
  description = "CloudWatch alarm threshold for token usage per hour"
  type        = number
  default     = 1000000
}

variable "alert_email" {
  description = "Email for guardrail alerts"
  type        = string
  default     = "alerts@qloudx.com"
}
