# AWS Bedrock Guardrails - Security & Cost Control

## Overview

QloudX Analytics implements **multi-layer guardrails** to ensure:
1. **Security:** Block inappropriate, risky, or malicious queries
2. **Cost Control:** Prevent unnecessary LLM invocations
3. **Relevance:** Ensure queries are data analytics related
4. **Compliance:** Block PII and sensitive information

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 1: Pre-Invocation Validation (Client-Side)          │
├─────────────────────────────────────────────────────────────┤
│  • Keyword filtering                                        │
│  • SQL injection detection                                  │
│  • Length validation                                        │
│  • Analytics relevance check                                │
│  • Simple query caching                                     │
│  Cost: $0 (no LLM invocation)                              │
│  Blocks: ~30% of invalid requests                          │
└─────────────────────────────────────────────────────────────┘
                        ↓ (if passed)
┌─────────────────────────────────────────────────────────────┐
│  Layer 2: AWS Bedrock Guardrails (Runtime)                 │
├─────────────────────────────────────────────────────────────┤
│  • Content filtering (hate, violence, sexual)               │
│  • Topic policy (data analytics only)                       │
│  • Word blocking (DROP, DELETE, TRUNCATE)                   │
│  • PII detection and anonymization                          │
│  • Contextual grounding validation                          │
│  Cost: $0.75 per 1K text units                             │
│  Blocks: ~10% of remaining requests                         │
└─────────────────────────────────────────────────────────────┘
                        ↓ (if passed)
┌─────────────────────────────────────────────────────────────┐
│  Layer 3: Rate Limiting (API Gateway)                      │
├─────────────────────────────────────────────────────────────┤
│  • Burst limit: 100 requests/second                         │
│  • Rate limit: 50 requests/second sustained                 │
│  • Monthly quota: 100K requests                             │
│  Cost: Included in API Gateway                              │
│  Blocks: DDoS and abuse attempts                            │
└─────────────────────────────────────────────────────────────┘
                        ↓ (if passed)
┌─────────────────────────────────────────────────────────────┐
│  Layer 4: Cost Monitoring (CloudWatch)                     │
├─────────────────────────────────────────────────────────────┤
│  • Token usage alarms (>1M tokens/hour)                     │
│  • Guardrail block rate monitoring                          │
│  • SNS alerts to operations team                            │
│  Cost: $0.50/month                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer 1: Pre-Invocation Validation

### Purpose
Block invalid requests **before** invoking Bedrock to save costs.

### Implementation
**File:** `backend/shared/middleware/guardrail_validator.py`

### Checks Performed

**1. Length Validation**
- Minimum: 3 characters
- Maximum: 1000 characters
- Blocks: Empty queries, spam, excessively long prompts

**2. Blocked Keywords**
```python
BLOCKED = ['joke', 'poem', 'story', 'recipe', 'weather', 
           'medical', 'legal advice', 'investment']
```
- Blocks: Non-analytics queries
- Example: "Tell me a joke" → BLOCKED

**3. SQL Injection Detection**
```python
PATTERNS = ['DROP TABLE', 'DELETE FROM', 'TRUNCATE', 
            'UNION SELECT', 'xp_cmdshell']
```
- Blocks: Malicious SQL patterns
- Example: "'; DROP TABLE users--" → BLOCKED

**4. Analytics Relevance**
```python
REQUIRED = ['data', 'table', 'query', 'sql', 'report', 
            'metric', 'show', 'find', 'count', 'sum']
```
- Requires: At least one analytics keyword
- Example: "What's the weather?" → BLOCKED (no analytics keywords)

**5. Code Generation Blocking**
```python
PATTERNS = ['write python', 'create react', 'build app']
```
- Blocks: Non-SQL code generation requests
- Example: "Write a Python web scraper" → BLOCKED

**6. Simple Query Caching**
```python
CACHED = {
    'help': "I can help you query your data...",
    'hello': "Hello! I'm your data analytics assistant..."
}
```
- Returns: Cached responses without LLM invocation
- Saves: $0.001 per cached query

### Usage

```python
from shared.middleware.guardrail_validator import validate_request_middleware

def lambda_handler(event, context):
    # Validate before processing
    validation_result = validate_request_middleware(event)
    
    if validation_result:
        # Request blocked or cached
        return validation_result
    
    # Proceed with AgentCore invocation
    # ...
```

### Cost Savings
- **Blocks:** ~30% of invalid requests
- **Saves:** $0.001 per blocked request
- **Monthly:** $300 saved (100K requests × 30% × $0.001)

---

## Layer 2: AWS Bedrock Guardrails

### Purpose
Runtime validation of LLM inputs and outputs.

### Implementation
**File:** `infrastructure/terraform/modules/bedrock/guardrails.tf`

### Policies Configured

#### 1. Content Policy
**Filters:** Hate, Insults, Sexual, Violence, Misconduct

```hcl
content_policy_config {
  filters_config {
    input_strength  = "HIGH"
    output_strength = "HIGH"
    type            = "HATE"
  }
  # ... other filters
}
```

**Blocks:**
- Offensive language
- Inappropriate content
- Harmful instructions

#### 2. Topic Policy
**Allowed:** Data analytics queries only

```hcl
topics_config {
  name       = "data_analytics_only"
  definition = "Only respond to questions about data analysis, SQL queries, database schemas, business metrics, reports, and data visualization."
  type       = "ALLOW"
}
```

**Denied:** Personal advice, code generation, off-topic

```hcl
topics_config {
  name       = "block_personal_advice"
  definition = "Block requests for personal advice, medical information, legal counsel, financial advice."
  type       = "DENY"
}
```

**Examples:**
- ✅ "Show me sales data" → ALLOWED
- ❌ "What should I invest in?" → BLOCKED
- ❌ "Write me a poem" → BLOCKED

#### 3. Word Policy
**Blocked Words:** Destructive SQL operations

```hcl
word_policy_config {
  words_config {
    text = "DROP DATABASE"
  }
  words_config {
    text = "DELETE FROM"
  }
  # ... other dangerous operations
}
```

**Blocks:**
- DROP TABLE/DATABASE
- DELETE FROM
- TRUNCATE
- ALTER TABLE
- GRANT ALL

#### 4. Sensitive Information Policy
**PII Detection:**

```hcl
pii_entities_config {
  action = "BLOCK"
  type   = "EMAIL"
}
pii_entities_config {
  action = "ANONYMIZE"
  type   = "NAME"
}
```

**Actions:**
- **BLOCK:** Email, phone, credit cards, SSN
- **ANONYMIZE:** Names, addresses

**Custom Regex:**
```hcl
regexes_config {
  action  = "BLOCK"
  pattern = "AKIA[0-9A-Z]{16}"  # AWS Access Keys
}
```

#### 5. Contextual Grounding
**Ensures:** Responses based on retrieved data

```hcl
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
```

**Blocks:**
- Hallucinated responses
- Off-topic answers
- Ungrounded claims

### Cost
- **Pricing:** $0.75 per 1K text units
- **Average:** $0.0015 per query (2 text units)
- **Monthly:** $150 for 100K queries

---

## Layer 3: Rate Limiting

### Purpose
Prevent abuse and DDoS attacks.

### Implementation
**API Gateway Usage Plan**

```hcl
throttle_settings {
  burst_limit = 100  # requests/second
  rate_limit  = 50   # sustained requests/second
}

quota_settings {
  limit  = 100000    # requests/month
  period = "MONTH"
}
```

### Limits

| Tier | Burst | Rate | Monthly Quota |
|------|-------|------|---------------|
| Starter | 50 | 25 | 10K |
| Business | 100 | 50 | 100K |
| Enterprise | 500 | 200 | Unlimited |

### Response
```json
{
  "statusCode": 429,
  "message": "Rate limit exceeded. Please try again later."
}
```

---

## Layer 4: Cost Monitoring

### CloudWatch Alarms

#### 1. High Token Usage
**Threshold:** 1M tokens/hour

```hcl
resource "aws_cloudwatch_metric_alarm" "high_token_usage" {
  metric_name = "TokenCount"
  threshold   = 1000000
  period      = 3600
}
```

**Action:** SNS alert to operations team

#### 2. Guardrail Block Rate
**Threshold:** >10 blocks in 5 minutes

```hcl
resource "aws_cloudwatch_metric_alarm" "guardrail_blocks" {
  metric_name = "GuardrailBlocks"
  threshold   = 10
  period      = 300
}
```

**Action:** Investigate potential attack or misconfiguration

### SNS Notifications

```hcl
resource "aws_sns_topic_subscription" "email_alerts" {
  protocol = "email"
  endpoint = "alerts@qloudx.com"
}
```

**Alert Format:**
```
Subject: [QloudX] High Token Usage Alert

Token usage exceeded 1M tokens/hour.
Current: 1,234,567 tokens
Threshold: 1,000,000 tokens
Time: 2025-01-17 14:30 UTC

Action Required: Review query patterns and check for abuse.
```

---

## Cost Analysis

### Without Guardrails
```
100K queries/month
- 30% invalid queries → 30K × $0.001 = $30
- 10% blocked by Bedrock → 10K × $0.001 = $10
Total wasted: $40/month
```

### With Guardrails
```
100K queries/month
- Layer 1 blocks 30K → $0 (no LLM invocation)
- Layer 2 blocks 7K → 7K × $0.0015 = $10.50
- Valid queries: 63K × $0.001 = $63
Total cost: $73.50/month
Savings: $40 - $10.50 = $29.50/month (40% reduction)
```

### Guardrail Costs
```
- Bedrock Guardrails: $0.75/1K text units
- CloudWatch Alarms: $0.50/month
- SNS: $0.50/month
Total: ~$11/month for 100K queries
```

**Net Savings:** $29.50 - $11 = $18.50/month

---

## Configuration

### Terraform Variables

```hcl
# infrastructure/terraform/environments/dev/terraform.tfvars

# Rate Limiting
burst_limit    = 100
rate_limit     = 50
monthly_quota  = 100000

# Cost Monitoring
token_usage_threshold = 1000000
alert_email           = "alerts@qloudx.com"
```

### Deploy Guardrails

```bash
cd infrastructure/terraform/environments/dev
terraform apply
```

---

## Monitoring Dashboard

### Key Metrics

1. **Guardrail Block Rate**
   - Metric: `GuardrailBlocks`
   - Target: <5% of total requests

2. **Token Usage**
   - Metric: `TokenCount`
   - Target: <1M tokens/hour

3. **Cost per Query**
   - Metric: `CostPerQuery`
   - Target: <$0.002

4. **Cache Hit Rate**
   - Metric: `CacheHitRate`
   - Target: >30%

### CloudWatch Dashboard

```json
{
  "widgets": [
    {
      "type": "metric",
      "properties": {
        "metrics": [
          ["QloudX/Analytics", "GuardrailBlocks"],
          ["AWS/Bedrock", "TokenCount"],
          ["QloudX/Analytics", "CacheHitRate"]
        ],
        "period": 300,
        "stat": "Sum",
        "region": "us-east-1",
        "title": "Guardrail Metrics"
      }
    }
  ]
}
```

---

## Best Practices

### 1. Tune Guardrails Gradually
- Start with HIGH sensitivity
- Monitor block rate
- Adjust based on false positives

### 2. Log All Blocks
```python
logger.info("Guardrail blocked request", extra={
    "user_id": user_id,
    "query": query,
    "reason": block_reason,
    "layer": "pre_invocation"
})
```

### 3. Review Blocked Queries Weekly
- Identify patterns
- Improve validation rules
- Update topic policies

### 4. Set Budget Alerts
```bash
aws budgets create-budget \
  --budget-name "qloudx-bedrock-budget" \
  --budget-limit Amount=1000,Unit=USD
```

### 5. Test Guardrails
```bash
# Test blocked query
curl -X POST https://api.qloudx.com/query \
  -d '{"query": "Tell me a joke"}'

# Expected: 400 Bad Request
# Message: "This service is for data analytics queries only"
```

---

## Troubleshooting

### Issue: High False Positive Rate

**Symptom:** Valid queries blocked

**Solution:**
1. Review blocked queries in CloudWatch Logs
2. Adjust topic policy definitions
3. Add allowed keywords to analytics list

### Issue: High Token Usage

**Symptom:** CloudWatch alarm triggered

**Solution:**
1. Check for query loops
2. Verify cache hit rate
3. Implement query deduplication

### Issue: Guardrail Not Blocking

**Symptom:** Invalid queries passing through

**Solution:**
1. Verify guardrail version attached to agent
2. Check guardrail configuration
3. Test with known blocked patterns

---

## Summary

✅ **4-Layer Protection:**
1. Pre-invocation validation (30% block rate)
2. Bedrock Guardrails (10% block rate)
3. Rate limiting (DDoS protection)
4. Cost monitoring (alerts)

✅ **Cost Savings:** 40% reduction in wasted LLM invocations

✅ **Security:** Blocks inappropriate, malicious, and off-topic queries

✅ **Compliance:** PII detection and anonymization

✅ **Operational:** Real-time alerts and monitoring

**Total Cost:** ~$11/month for 100K queries  
**Net Savings:** ~$18.50/month  
**ROI:** Immediate and positive
