# Lambda Auto-Update Mechanism

## Overview

This module implements an **automatic ZIP packaging and hash tracking system** for Lambda functions. When you modify any Python source file, Terraform automatically detects the change, re-packages the ZIP file, and updates the Lambda function.

## How It Works

### 1. Archive Data Source

Terraform uses the `archive_file` data source to automatically create ZIP files from source Python files:

```hcl
data "archive_file" "get_schema" {
  type        = "zip"
  source_file = "${path.module}/../../../../backend/agentcore/tools/schema_tools/get_schema.py"
  output_path = "${path.module}/../../../../backend/agentcore/tools/schema_tools/get_schema.zip"
}
```

**What this does:**
- Monitors the source `.py` file for changes
- Automatically creates/updates the `.zip` file when source changes
- Calculates a hash of the source file content

### 2. Source Code Hash Tracking

The Lambda function uses the hash from the archive data source:

```hcl
resource "aws_lambda_function" "get_schema" {
  filename         = data.archive_file.get_schema.output_path
  source_code_hash = data.archive_file.get_schema.output_base64sha256
  # ... other configuration
}
```

**What this does:**
- `source_code_hash` tells AWS Lambda when code has changed
- AWS automatically updates the Lambda function when hash changes
- No manual intervention needed

## Workflow Example

### Scenario: You modify `enrich_schema.py`

1. **Edit the file:**
   ```bash
   # Edit backend/agentcore/tools/schema_tools/enrich_schema.py
   # Add new functionality or fix a bug
   ```

2. **Run Terraform plan:**
   ```bash
   cd infrastructure/terraform/environments/dev
   terraform plan
   ```

3. **Terraform detects the change:**
   ```
   Terraform will perform the following actions:
   
     # module.lambda_tools.data.archive_file.enrich_schema will be read during apply
     # (config refers to values not yet known)
    
     # module.lambda_tools.aws_lambda_function.enrich_schema will be updated in-place
     ~ resource "aws_lambda_function" "enrich_schema" {
         ~ last_modified    = "2025-11-19T10:30:00.000+0000" -> (known after apply)
         ~ source_code_hash = "old_hash_value" -> "new_hash_value"
         # (other attributes unchanged)
       }
   
   Plan: 0 to add, 1 to change, 0 to destroy.
   ```

4. **Apply the changes:**
   ```bash
   terraform apply
   ```

5. **Result:**
   - ZIP file automatically regenerated
   - Lambda function code updated in AWS
   - New version deployed instantly

## Benefits

### ✅ Automatic Detection
- No need to manually run packaging scripts
- Terraform detects source file changes automatically
- Works with `terraform plan` and `terraform apply`

### ✅ Hash-Based Updates
- Only updates when source code actually changes
- Efficient - doesn't redeploy if nothing changed
- Reliable - based on file content hash, not timestamps

### ✅ No Manual Steps
- No need to run `package_lambdas.py` before Terraform
- No need to remember to update ZIP files
- Integrated into normal Terraform workflow

### ✅ Version Control Friendly
- ZIP files can be gitignored (they're auto-generated)
- Only source `.py` files need to be committed
- Reproducible builds from source

## Supported Lambda Functions

Currently auto-packaged:

1. **get_schema** - `schema_tools/get_schema.py`
2. **execute_athena** - `query_tools/execute_athena.py`
3. **validate_sql** - `query_tools/validate_sql.py`

## Adding New Lambda Functions

To add a new Lambda function with auto-packaging:

### Step 1: Create the Python file
```bash
# Create your Lambda function
backend/agentcore/tools/query_tools/my_new_function.py
```

### Step 2: Add archive data source
```hcl
data "archive_file" "my_new_function" {
  type        = "zip"
  source_file = "${path.module}/../../../../backend/agentcore/tools/query_tools/my_new_function.py"
  output_path = "${path.module}/../../../../backend/agentcore/tools/query_tools/my_new_function.zip"
}
```

### Step 3: Create Lambda resource
```hcl
resource "aws_lambda_function" "my_new_function" {
  filename         = data.archive_file.my_new_function.output_path
  function_name    = "${var.project_name}-my-new-function-${var.environment}"
  role            = aws_iam_role.lambda_tools.arn
  handler         = "my_new_function.lambda_handler"
  source_code_hash = data.archive_file.my_new_function.output_base64sha256
  runtime         = "python3.11"
  timeout         = 30
  memory_size     = 512
  architectures   = ["arm64"]
  
  tags = var.tags
}
```

### Step 4: Deploy
```bash
terraform plan
terraform apply
```

## Advanced: Multi-File Lambda Functions

For Lambda functions that need multiple files or dependencies:

### Option 1: Use `source_dir` instead of `source_file`

```hcl
data "archive_file" "complex_function" {
  type        = "zip"
  source_dir  = "${path.module}/../../../../backend/agentcore/tools/complex_function/"
  output_path = "${path.module}/../../../../backend/agentcore/tools/complex_function.zip"
}
```

**Directory structure:**
```
backend/agentcore/tools/complex_function/
├── main.py              # Lambda handler
├── utils.py             # Helper functions
├── config.json          # Configuration
└── requirements.txt     # Dependencies (if needed)
```

### Option 2: Use `excludes` for selective packaging

```hcl
data "archive_file" "selective_function" {
  type        = "zip"
  source_dir  = "${path.module}/../../../../backend/agentcore/tools/my_function/"
  output_path = "${path.module}/../../../../backend/agentcore/tools/my_function.zip"
  
  excludes = [
    "tests",
    "*.pyc",
    "__pycache__",
    ".pytest_cache",
    "*.md"
  ]
}
```

## Troubleshooting

### Issue: ZIP file not updating

**Symptom:** You changed the Python file but Lambda still has old code

**Solution:**
```bash
# Force Terraform to refresh
terraform refresh

# Or delete the ZIP and re-plan
rm backend/agentcore/tools/schema_tools/get_schema.zip
terraform plan
```

### Issue: "Error creating zip file"

**Symptom:** Terraform can't create the ZIP file

**Possible causes:**
1. Source file doesn't exist
2. Output directory doesn't have write permissions
3. File is locked by another process

**Solution:**
```bash
# Check if source file exists
ls backend/agentcore/tools/schema_tools/get_schema.py

# Check permissions
# Windows: Right-click folder → Properties → Security
# Linux/Mac: ls -la backend/agentcore/tools/schema_tools/
```

### Issue: Lambda function not updating in AWS

**Symptom:** Terraform says "no changes" but you modified the code

**Solution:**
```bash
# Check if archive data source sees the change
terraform plan -target=module.lambda_tools.data.archive_file.get_schema

# Force replacement
terraform taint module.lambda_tools.aws_lambda_function.get_schema
terraform apply
```

## Performance Considerations

### Build Time
- **Single file:** ~1 second per Lambda
- **Directory with dependencies:** ~5-10 seconds per Lambda
- **Large dependencies:** Consider using Lambda Layers

### Storage
- ZIP files are stored locally (gitignored)
- Terraform state tracks the hash, not the full ZIP
- AWS Lambda stores the actual deployment package

## Best Practices

### 1. Keep Functions Small
```python
# Good: Single responsibility
def lambda_handler(event, context):
    return process_schema(event['database'])

# Avoid: Multiple responsibilities
def lambda_handler(event, context):
    # Don't mix schema, query, and validation logic
```

### 2. Use Environment Variables
```hcl
environment {
  variables = {
    GLUE_DATABASE  = var.glue_database
    LOG_LEVEL      = "INFO"
    CACHE_TTL      = "3600"
  }
}
```

### 3. Version Your Functions
```hcl
resource "aws_lambda_function" "get_schema" {
  # ... configuration
  publish = true  # Creates a new version on each update
}
```

### 4. Test Locally First
```bash
# Test your Lambda function locally
python backend/agentcore/tools/schema_tools/get_schema.py
```

## Comparison: Manual vs Auto-Update

### Manual Approach (Old)
```bash
# Step 1: Edit Python file
vim backend/agentcore/tools/schema_tools/get_schema.py

# Step 2: Run packaging script
python backend/agentcore/tools/package_lambdas.py

# Step 3: Run Terraform
cd infrastructure/terraform/environments/dev
terraform plan
terraform apply
```

### Auto-Update Approach (New)
```bash
# Step 1: Edit Python file
vim backend/agentcore/tools/schema_tools/get_schema.py

# Step 2: Run Terraform (packaging happens automatically)
cd infrastructure/terraform/environments/dev
terraform plan
terraform apply
```

**Time saved:** ~30 seconds per deployment  
**Error reduction:** No risk of forgetting to package  
**Developer experience:** Seamless and intuitive

## CI/CD Integration

The auto-update mechanism works seamlessly in CI/CD:

```yaml
# GitHub Actions example
name: Deploy Lambda Functions

on:
  push:
    paths:
      - 'backend/agentcore/tools/**/*.py'

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v2
      
      - name: Terraform Init
        run: |
          cd infrastructure/terraform/environments/dev
          terraform init
      
      - name: Terraform Apply
        run: |
          cd infrastructure/terraform/environments/dev
          terraform apply -auto-approve
        # No need to run package_lambdas.py!
```

## Migration Guide

If you have existing manually-packaged Lambda functions:

### Step 1: Backup existing ZIP files (optional)
```bash
cp backend/agentcore/tools/schema_tools/*.zip /backup/
```

### Step 2: Update Terraform configuration
Replace manual `filename` and `source_code_hash` with archive data source (already done in this module)

### Step 3: Run Terraform
```bash
terraform init -upgrade  # Get archive provider
terraform plan           # Should show no changes if code is same
terraform apply
```

### Step 4: Test
```bash
# Modify a Python file
echo "# Test change" >> backend/agentcore/tools/schema_tools/get_schema.py

# Verify Terraform detects it
terraform plan  # Should show Lambda update
```

### Step 5: Clean up (optional)
```bash
# Remove manual packaging script if no longer needed
# rm backend/agentcore/tools/package_lambdas.py
```

## Summary

The auto-update mechanism provides:
- ✅ Automatic ZIP packaging
- ✅ Hash-based change detection
- ✅ Seamless Terraform integration
- ✅ No manual steps required
- ✅ CI/CD friendly
- ✅ Version control friendly

**Result:** Faster development, fewer errors, better developer experience!
