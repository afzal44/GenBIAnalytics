variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "qloudx-analytics"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
}

variable "metadata_table_name" {
  description = "DynamoDB metadata cache table name"
  type        = string
}

variable "usage_logs_table" {
  description = "DynamoDB usage logs table name"
  type        = string
}

variable "data_lake_bucket" {
  description = "S3 data lake bucket name"
  type        = string
}

variable "results_bucket" {
  description = "S3 query results bucket name"
  type        = string
}

variable "glue_database" {
  description = "Glue catalog database name"
  type        = string
}

variable "athena_workgroup" {
  description = "Athena workgroup name"
  type        = string
}

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}
