variable "project_name" {
  description = "Project name"
  type        = string
  default     = "qloudx-analytics"
}

variable "environment" {
  description = "Environment"
  type        = string
}

variable "cognito_user_pool_arn" {
  description = "Cognito User Pool ARN"
  type        = string
}

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}
