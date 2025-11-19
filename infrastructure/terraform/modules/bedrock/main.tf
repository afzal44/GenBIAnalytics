# Bedrock Knowledge Base Module for Semantic Schema Embeddings

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# OpenSearch Serverless Collection for Vector Storage
resource "aws_opensearchserverless_security_policy" "encryption" {
  name = "${var.project_name}-kb-encryption-${var.environment}"
  type = "encryption"
  
  policy = jsonencode({
    Rules = [
      {
        Resource = [
          "collection/${var.project_name}-schema-kb-${var.environment}"
        ]
        ResourceType = "collection"
      }
    ]
    AWSOwnedKey = true
  })
}

resource "aws_opensearchserverless_security_policy" "network" {
  name = "${var.project_name}-kb-network-${var.environment}"
  type = "network"
  
  policy = jsonencode([
    {
      Rules = [
        {
          Resource = [
            "collection/${var.project_name}-schema-kb-${var.environment}"
          ]
          ResourceType = "collection"
        }
      ]
      AllowFromPublic = true
    }
  ])
}

resource "aws_opensearchserverless_collection" "knowledge_base" {
  name = "${var.project_name}-schema-kb-${var.environment}"
  type = "VECTORSEARCH"
  
  depends_on = [
    aws_opensearchserverless_security_policy.encryption,
    aws_opensearchserverless_security_policy.network
  ]
  
  tags = var.tags
}

# IAM Role for Knowledge Base
resource "aws_iam_role" "knowledge_base" {
  name = "${var.project_name}-kb-role-${var.environment}"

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

# Policy for Bedrock to access OpenSearch
resource "aws_iam_role_policy" "opensearch_access" {
  name = "opensearch-access"
  role = aws_iam_role.knowledge_base.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "aoss:APIAccessAll"
        ]
        Resource = aws_opensearchserverless_collection.knowledge_base.arn
      }
    ]
  })
}

# Policy for Bedrock to access S3 (semantic documents)
resource "aws_iam_role_policy" "s3_access" {
  name = "s3-access"
  role = aws_iam_role.knowledge_base.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          "arn:aws:s3:::${var.project_name}-semantic-schema-*",
          "arn:aws:s3:::${var.project_name}-semantic-schema-*/*"
        ]
      }
    ]
  })
}

# Policy for Bedrock to use embedding model
resource "aws_iam_role_policy" "bedrock_model_access" {
  name = "bedrock-model-access"
  role = aws_iam_role.knowledge_base.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "bedrock:InvokeModel"
        ]
        Resource = "arn:aws:bedrock:${var.aws_region}::foundation-model/amazon.titan-embed-text-v1"
      }
    ]
  })
}

# S3 Bucket for Semantic Schema Documents
resource "aws_s3_bucket" "semantic_schema" {
  bucket = "${var.project_name}-semantic-schema-${var.environment}"
  
  tags = var.tags
}

resource "aws_s3_bucket_versioning" "semantic_schema" {
  bucket = aws_s3_bucket.semantic_schema.id
  
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "semantic_schema" {
  bucket = aws_s3_bucket.semantic_schema.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Outputs
output "opensearch_collection_arn" {
  value = aws_opensearchserverless_collection.knowledge_base.arn
}

output "opensearch_collection_endpoint" {
  value = aws_opensearchserverless_collection.knowledge_base.collection_endpoint
}

output "knowledge_base_role_arn" {
  value = aws_iam_role.knowledge_base.arn
}

output "semantic_schema_bucket" {
  value = aws_s3_bucket.semantic_schema.bucket
}
