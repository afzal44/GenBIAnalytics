variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "qloudx-analytics"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
}

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}
