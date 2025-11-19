# Lambda Tools Packaging

## Overview

This directory contains Lambda functions that are used by the Bedrock agents as tools. Before deploying with Terraform, these Python files must be packaged into ZIP files.

## Lambda Functions

### Query Tools (`query_tools/`)
1. **execute_athena.py** - Executes SQL queries on Amazon Athena
2. **validate_sql.py** - Validates SQL syntax using Athena EXPLAIN
3. **classify_query_pattern.py** - Classifies query patterns (TOP_N, AGGREGATION, etc.)
4. **get_query_examples.py** - Retrieves example queries for few-shot learning
5. **refine_sql.py** - Refines and optimizes SQL queries

### Schema Tools (`schema_tools/`)
1. **get_schema.py** - Retrieves database schema from AWS Glue
2. **search_semantic_schema.py** - Searches schema using semantic embeddings
3. **enrich_schema.py** - Enriches schema with business context
4. **semantic_schema_builder.py** - Builds semantic schema index

## Packaging Lambda Functions

### Automatic Packaging (Recommended)

Run the packaging script to create all ZIP files:

```bash
# From project root
python backend/agentcore/tools/package_lambdas.py
```

This will create ZIP files in the same directories as the source files:
- `query_tools/execute_athena.zip`
- `query_tools/validate_sql.zip`
- `schema_tools/get_schema.zip`
- `schema_tools/search_semantic_schema.zip`
- `schema_tools/enrich_schema.zip`

### Manual Packaging

If you need to package a single function:

```bash
# Windows PowerShell
Compress-Archive -Path backend\agentcore\tools\query_tools\execute_athena.py -DestinationPath backend\agentcore\tools\query_tools\execute_athena.zip -Force

# Linux/Mac
cd backend/agentcore/tools/query_tools
zip execute_athena.zip execute_athena.py
```

## Deployment Workflow

### Step 1: Package Lambda Functions
```bash
python backend/agentcore/tools/package_lambdas.py
```

### Step 2: Deploy with Terraform
```bash
cd infrastructure/terraform/environments/dev
terraform init
terraform plan
terraform apply
```

## File Structure

```
backend/agentcore/tools/
├── package_lambdas.py          # Packaging script
├── README.md                   # This file
├── query_tools/
│   ├── execute_athena.py       # Source
│   ├── execute_athena.zip      # Packaged (generated)
│   ├── validate_sql.py
│   ├── validate_sql.zip        # Packaged (generated)
│   ├── classify_query_pattern.py
│   ├── get_query_examples.py
│   ├── refine_sql.py
│   └── tool_spec.json          # Tool specifications
└── schema_tools/
    ├── get_schema.py           # Source
    ├── get_schema.zip          # Packaged (generated)
    ├── search_semantic_schema.py
    ├── search_semantic_schema.zip  # Packaged (generated)
    ├── enrich_schema.py
    ├── enrich_schema.zip       # Packaged (generated)
    ├── semantic_schema_builder.py
    └── tool_spec.json          # Tool specifications
```

## Adding New Lambda Functions

1. Create your Python file in the appropriate directory
2. Add it to the `lambda_functions` list in `package_lambdas.py`
3. Run the packaging script
4. Update Terraform configuration to deploy the new function

## Dependencies

Lambda functions use only Python standard library to minimize package size. If you need external dependencies:

1. Create a `requirements.txt` in the tool directory
2. Install dependencies to a local directory:
   ```bash
   pip install -r requirements.txt -t ./package
   ```
3. Update `package_lambdas.py` to include the package directory
4. Package everything together

## Testing Lambda Functions Locally

You can test Lambda functions locally before packaging:

```python
# Example: Test execute_athena.py
import sys
sys.path.append('backend/agentcore/tools/query_tools')
from execute_athena import lambda_handler

# Mock event
event = {
    'sql': 'SELECT * FROM my_table LIMIT 10',
    'tenant_id': 'test-tenant'
}

# Mock context
class Context:
    function_name = 'test'
    request_id = 'test-123'

result = lambda_handler(event, Context())
print(result)
```

## Troubleshooting

### ZIP files not found during Terraform apply
**Solution:** Run `python backend/agentcore/tools/package_lambdas.py` before Terraform

### Lambda function fails in AWS
**Solution:** Check CloudWatch Logs for the Lambda function

### Package size too large
**Solution:** 
- Remove unnecessary dependencies
- Use Lambda Layers for shared dependencies
- Optimize code to reduce size

### Permission errors
**Solution:** Ensure Lambda execution role has necessary permissions (configured in Terraform)

## CI/CD Integration

Add this to your CI/CD pipeline before Terraform:

```yaml
# GitHub Actions example
- name: Package Lambda Functions
  run: python backend/agentcore/tools/package_lambdas.py

- name: Terraform Apply
  run: |
    cd infrastructure/terraform/environments/dev
    terraform init
    terraform apply -auto-approve
```

## Notes

- ZIP files are gitignored (see `.gitignore`)
- Always package before deploying
- Lambda functions should be stateless
- Use environment variables for configuration
- Keep functions small and focused (single responsibility)
