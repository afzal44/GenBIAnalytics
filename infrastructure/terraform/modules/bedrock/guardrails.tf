# AWS Bedrock Guardrails for Security and Cost Control

# Guardrail for Content Filtering and Query Validation
resource "aws_bedrockagent_guardrail" "qloudx_guardrail" {
  name                      = "${var.project_name}-guardrail-${var.environment}"
  description               = "Security and operational guardrails for QloudX Analytics"
  blocked_input_messaging   = "Your request cannot be processed as it doesn't relate to data analytics queries. Please ask questions about your data, tables, or business metrics."
  blocked_outputs_messaging = "The response was blocked as it doesn't contain relevant data analytics information."

  # Content Policy - Block inappropriate content
  content_policy_config {
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type            = "HATE"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type            = "INSULTS"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type            = "SEXUAL"
    }
    filters_config {
      input_strength  = "HIGH"
      output_strength = "HIGH"
      type            = "VIOLENCE"
    }
    filters_config {
      input_strength  = "MEDIUM"
      output_strength = "MEDIUM"
      type            = "MISCONDUCT"
    }
  }

  # Topic Policy - Only allow data analytics queries
  topic_policy_config {
    topics_config {
      name       = "data_analytics_only"
      definition = "Only respond to questions about data analysis, SQL queries, database schemas, business metrics, reports, and data visualization. Block all other topics."
      examples   = [
        "Show me sales data",
        "What tables are available?",
        "Generate a report on customer revenue",
        "How many orders last month?"
      ]
      type = "ALLOW"
    }
    
    topics_config {
      name       = "block_personal_advice"
      definition = "Block requests for personal advice, medical information, legal counsel, financial advice, or any non-data-analytics topics."
      examples   = [
        "What should I invest in?",
        "How do I fix my car?",
        "Tell me a joke",
        "Write me a poem"
      ]
      type = "DENY"
    }
    
    topics_config {
      name       = "block_code_generation"
      definition = "Block requests to generate application code, scripts, or programs unrelated to SQL queries."
      examples   = [
        "Write a Python web scraper",
        "Create a React component",
        "Build me a mobile app"
      ]
      type = "DENY"
    }
  }

  # Word Policy - Block sensitive operations
  word_policy_config {
    words_config {
      text = "DROP DATABASE"
    }
    words_config {
      text = "DROP TABLE"
    }
    words_config {
      text = "DELETE FROM"
    }
    words_config {
      text = "TRUNCATE"
    }
    words_config {
      text = "ALTER TABLE"
    }
    words_config {
      text = "CREATE USER"
    }
    words_config {
      text = "GRANT ALL"
    }
    
    managed_word_lists_config {
      type = "PROFANITY"
    }
  }

  # Sensitive Information Policy - Block PII in responses
  sensitive_information_policy_config {
    pii_entities_config {
      action = "BLOCK"
      type   = "EMAIL"
    }
    pii_entities_config {
      action = "BLOCK"
      type   = "PHONE"
    }
    pii_entities_config {
      action = "BLOCK"
      type   = "CREDIT_DEBIT_CARD_NUMBER"
    }
    pii_entities_config {
      action = "BLOCK"
      type   = "US_SOCIAL_SECURITY_NUMBER"
    }
    pii_entities_config {
      action = "ANONYMIZE"
      type   = "NAME"
    }
    pii_entities_config {
      action = "ANONYMIZE"
      type   = "ADDRESS"
    }
    
    # Regex patterns for custom sensitive data
    regexes_config {
      action      = "BLOCK"
      description = "Block AWS Access Keys"
      name        = "aws_access_key"
      pattern     = "AKIA[0-9A-Z]{16}"
    }
    regexes_config {
      action      = "BLOCK"
      description = "Block API Keys"
      name        = "api_key"
      pattern     = "api[_-]?key[_-]?[=:][\\s]*['\"]?[a-zA-Z0-9]{32,}['\"]?"
    }
  }

  # Contextual Grounding - Ensure responses are based on retrieved data
  contextual_grounding_policy_config {
    filters_config {
      threshold = 0.75
      type      = "GROUNDING"
    }
    filters_config {
      threshold = 0.75
      type      = "RELEVANCE"
    }
  }

  tags = var.tags
}

# Guardrail Version
resource "aws_bedrockagent_guardrail_version" "qloudx_guardrail_v1" {
  guardrail_arn = aws_bedrockagent_guardrail.qloudx_guardrail.guardrail_arn
  description   = "Production version of QloudX guardrails"
}

# Cost Control - Rate Limiting via API Gateway
resource "aws_api_gateway_usage_plan" "cost_control" {
  name        = "${var.project_name}-usage-plan-${var.environment}"
  description = "Rate limiting for cost control"

  throttle_settings {
    burst_limit = var.burst_limit
    rate_limit  = var.rate_limit
  }

  quota_settings {
    limit  = var.monthly_quota
    period = "MONTH"
  }

  tags = var.tags
}

# CloudWatch Alarm for Cost Monitoring
resource "aws_cloudwatch_metric_alarm" "high_token_usage" {
  alarm_name          = "${var.project_name}-high-token-usage-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "TokenCount"
  namespace           = "AWS/Bedrock"
  period              = 3600
  statistic           = "Sum"
  threshold           = var.token_usage_threshold
  alarm_description   = "Alert when token usage exceeds threshold"
  alarm_actions       = [aws_sns_topic.guardrail_alerts.arn]

  dimensions = {
    ModelId = "anthropic.claude-3-5-haiku-20241022-v1:0"
  }

  tags = var.tags
}

resource "aws_cloudwatch_metric_alarm" "guardrail_blocks" {
  alarm_name          = "${var.project_name}-guardrail-blocks-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "GuardrailBlocks"
  namespace           = "QloudX/Analytics"
  period              = 300
  statistic           = "Sum"
  threshold           = 10
  alarm_description   = "Alert when guardrails block too many requests"
  alarm_actions       = [aws_sns_topic.guardrail_alerts.arn]

  tags = var.tags
}

# SNS Topic for Alerts
resource "aws_sns_topic" "guardrail_alerts" {
  name = "${var.project_name}-guardrail-alerts-${var.environment}"
  tags = var.tags
}

resource "aws_sns_topic_subscription" "email_alerts" {
  topic_arn = aws_sns_topic.guardrail_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

# Outputs
output "guardrail_id" {
  value = aws_bedrockagent_guardrail.qloudx_guardrail.guardrail_id
}

output "guardrail_arn" {
  value = aws_bedrockagent_guardrail.qloudx_guardrail.guardrail_arn
}

output "guardrail_version" {
  value = aws_bedrockagent_guardrail_version.qloudx_guardrail_v1.version
}
