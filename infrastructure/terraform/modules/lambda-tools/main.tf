# Lambda Tools Module - MCP Tools for AgentCore

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# IAM Role for Lambda Tools
resource "aws_iam_role" "lambda_tools" {
  name = "${var.project_name}-lambda-tools-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = var.tags
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_tools.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_role_policy" "lambda_permissions" {
  name = "tool-permissions"
  role = aws_iam_role.lambda_tools.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "glue:GetDatabase",
          "glue:GetTable",
          "glue:GetTables",
          "glue:GetPartitions"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "athena:StartQueryExecution",
          "athena:GetQueryExecution",
          "athena:GetQueryResults",
          "athena:StopQueryExecution"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket"
        ]
        Resource = [
          "arn:aws:s3:::${var.data_lake_bucket}",
          "arn:aws:s3:::${var.data_lake_bucket}/*",
          "arn:aws:s3:::${var.results_bucket}",
          "arn:aws:s3:::${var.results_bucket}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          "arn:aws:dynamodb:*:*:table/${var.metadata_table_name}",
          "arn:aws:dynamodb:*:*:table/${var.usage_logs_table}"
        ]
      }
    ]
  })
}

# Lambda Function: Get Schema
resource "aws_lambda_function" "get_schema" {
  filename         = "${path.module}/../../../../backend/agentcore/tools/schema_tools/get_schema.zip"
  function_name    = "${var.project_name}-get-schema-${var.environment}"
  role            = aws_iam_role.lambda_tools.arn
  handler         = "get_schema.lambda_handler"
  source_code_hash = fileexists("${path.module}/../../../../backend/agentcore/tools/schema_tools/get_schema.zip") ? filebase64sha256("${path.module}/../../../../backend/agentcore/tools/schema_tools/get_schema.zip") : ""
  runtime         = "python3.11"
  timeout         = 30
  memory_size     = 512
  architectures   = ["arm64"]

  environment {
    variables = {
      METADATA_TABLE = var.metadata_table_name
      GLUE_DATABASE  = var.glue_database
    }
  }

  tags = var.tags
}

# Lambda Function: Execute Athena
resource "aws_lambda_function" "execute_athena" {
  filename         = "${path.module}/../../../../backend/agentcore/tools/query_tools/execute_athena.zip"
  function_name    = "${var.project_name}-execute-athena-${var.environment}"
  role            = aws_iam_role.lambda_tools.arn
  handler         = "execute_athena.lambda_handler"
  source_code_hash = fileexists("${path.module}/../../../../backend/agentcore/tools/query_tools/execute_athena.zip") ? filebase64sha256("${path.module}/../../../../backend/agentcore/tools/query_tools/execute_athena.zip") : ""
  runtime         = "python3.11"
  timeout         = 300
  memory_size     = 1024
  architectures   = ["arm64"]

  environment {
    variables = {
      ATHENA_WORKGROUP = var.athena_workgroup
      RESULTS_BUCKET   = var.results_bucket
      USAGE_LOGS_TABLE = var.usage_logs_table
    }
  }

  tags = var.tags
}

# Lambda Function: Validate SQL
resource "aws_lambda_function" "validate_sql" {
  filename         = "${path.module}/../../../../backend/agentcore/tools/query_tools/validate_sql.zip"
  function_name    = "${var.project_name}-validate-sql-${var.environment}"
  role            = aws_iam_role.lambda_tools.arn
  handler         = "validate_sql.lambda_handler"
  source_code_hash = fileexists("${path.module}/../../../../backend/agentcore/tools/query_tools/validate_sql.zip") ? filebase64sha256("${path.module}/../../../../backend/agentcore/tools/query_tools/validate_sql.zip") : ""
  runtime         = "python3.11"
  timeout         = 30
  memory_size     = 512
  architectures   = ["arm64"]

  environment {
    variables = {
      ATHENA_WORKGROUP = var.athena_workgroup
      RESULTS_BUCKET   = var.results_bucket
    }
  }

  tags = var.tags
}

# Outputs
output "tool_arns" {
  value = [
    aws_lambda_function.get_schema.arn,
    aws_lambda_function.execute_athena.arn,
    aws_lambda_function.validate_sql.arn
  ]
}

output "get_schema_function_name" {
  value = aws_lambda_function.get_schema.function_name
}

output "execute_athena_function_name" {
  value = aws_lambda_function.execute_athena.function_name
}
