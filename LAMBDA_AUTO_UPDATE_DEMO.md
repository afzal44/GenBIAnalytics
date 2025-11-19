# Lambda Auto-Update Mechanism - Demo

## ✅ Implementation Complete!

Your Lambda functions now have **automatic ZIP packaging and hash-based update detection**. Here's what changed and how to use it.

---

## 🎯 What Was Implemented

### Before (Manual Process)
```bash
# 1. Edit Python file
vim backend/agentcore/tools/schema_tools/get_schema.py

# 2. Run packaging script
python backend/agentcore/tools/package_lambdas.py

# 3. Run Terraform
cd infrastructure/terraform/environments/dev
terraform plan
terraform apply
```

### After (Automatic Process)
```bash
# 1. Edit Python file
vim backend/agentcore/tools/schema_tools/get_schema.py

# 2. Run Terraform (packaging happens automatically!)
cd infrastructure/terraform/environments/dev
terraform plan
terraform apply
```

---

## 🔍 How It Works

### 1. Archive Data Source
Terraform now uses `archive_file` data source to monitor source files:

```hcl
data "archive_file" "get_schema" {
  type        = "zip"
  source_file = "backend/agentcore/tools/schema_tools/get_schema.py"
  output_path = "backend/agentcore/tools/schema_tools/get_schema.zip"
}
```

### 2. Automatic Hash Tracking
Lambda functions use the hash from the archive:

```hcl
resource "aws_lambda_function" "get_schema" {
  filename         = data.archive_file.get_schema.output_path
  source_code_hash = data.archive_file.get_schema.output_base64sha256
  # Terraform automatically detects when this hash changes!
}
```

---

## 🧪 Test It Yourself

### Test 1: Modify a Lambda Function

1. **Edit a Python file:**
   ```bash
   # Add a comment to get_schema.py
   echo "# Updated on $(date)" >> backend/agentcore/tools/schema_tools/get_schema.py
   ```

2. **Run Terraform plan:**
   ```bash
   cd infrastructure/terraform/environments/dev
   terraform plan
   ```

3. **Observe the output:**
   ```
   Terraform will perform the following actions:
   
     # module.lambda_tools.data.archive_file.get_schema will be read during apply
     
     # module.lambda_tools.aws_lambda_function.get_schema will be updated in-place
     ~ resource "aws_lambda_function" "get_schema" {
         ~ last_modified    = "2025-11-19T10:30:00.000+0000" -> (known after apply)
         ~ source_code_hash = "old_hash" -> "new_hash"
       }
   
   Plan: 0 to add, 1 to change, 0 to destroy.
   ```

4. **Apply the change:**
   ```bash
   terraform apply
   ```

5. **Verify in AWS Console:**
   - Go to Lambda → Functions → `qloudx-analytics-get-schema-dev`
   - Check "Last modified" timestamp
   - View the code to see your changes

### Test 2: No Changes = No Updates

1. **Run plan again without changes:**
   ```bash
   terraform plan
   ```

2. **Observe the output:**
   ```
   No changes. Your infrastructure matches the configuration.
   ```

3. **Result:** Terraform is smart enough to know nothing changed!

---

## 📊 Comparison: Before vs After

| Aspect | Manual (Before) | Automatic (Now) |
|--------|----------------|-----------------|
| **Steps** | 3 steps | 2 steps |
| **Time** | ~60 seconds | ~30 seconds |
| **Error Risk** | High (forget to package) | Low (automatic) |
| **CI/CD** | Requires extra step | Works out of box |
| **Developer Experience** | Tedious | Seamless |
| **Hash Tracking** | Manual | Automatic |

---

## 🚀 Updated Lambda Functions

All three Lambda functions now have auto-update:

### 1. get_schema
- **Source:** `backend/agentcore/tools/schema_tools/get_schema.py`
- **Auto-packaged:** ✅
- **Hash tracked:** ✅

### 2. execute_athena
- **Source:** `backend/agentcore/tools/query_tools/execute_athena.py`
- **Auto-packaged:** ✅
- **Hash tracked:** ✅

### 3. validate_sql
- **Source:** `backend/agentcore/tools/query_tools/validate_sql.py`
- **Auto-packaged:** ✅
- **Hash tracked:** ✅

---

## 📝 New Workflow

### Daily Development

```bash
# 1. Make changes to Lambda functions
vim backend/agentcore/tools/schema_tools/get_schema.py
vim backend/agentcore/tools/query_tools/execute_athena.py

# 2. Test locally (optional)
python backend/agentcore/tools/schema_tools/get_schema.py

# 3. Deploy with Terraform
cd infrastructure/terraform/environments/dev
terraform plan    # Review changes
terraform apply   # Deploy automatically
```

### What Happens Behind the Scenes

```
1. You edit: get_schema.py
   ↓
2. Terraform detects: File hash changed
   ↓
3. Archive data source: Creates new get_schema.zip
   ↓
4. Lambda resource: Sees new source_code_hash
   ↓
5. AWS Lambda: Updates function code
   ↓
6. Done! New code is live
```

---

## 🎓 Advanced Usage

### Adding a New Lambda Function

Want to add a new Lambda with auto-update? Here's how:

1. **Create the Python file:**
   ```bash
   # Create new Lambda function
   cat > backend/agentcore/tools/query_tools/optimize_query.py << 'EOF'
   def lambda_handler(event, context):
       query = event.get('query', '')
       # Your optimization logic here
       return {'optimized_query': query}
   EOF
   ```

2. **Add to Terraform:**
   ```hcl
   # In infrastructure/terraform/modules/lambda-tools/main.tf
   
   data "archive_file" "optimize_query" {
     type        = "zip"
     source_file = "${path.module}/../../../../backend/agentcore/tools/query_tools/optimize_query.py"
     output_path = "${path.module}/../../../../backend/agentcore/tools/query_tools/optimize_query.zip"
   }
   
   resource "aws_lambda_function" "optimize_query" {
     filename         = data.archive_file.optimize_query.output_path
     function_name    = "${var.project_name}-optimize-query-${var.environment}"
     role            = aws_iam_role.lambda_tools.arn
     handler         = "optimize_query.lambda_handler"
     source_code_hash = data.archive_file.optimize_query.output_base64sha256
     runtime         = "python3.11"
     timeout         = 30
     memory_size     = 512
     architectures   = ["arm64"]
     
     tags = var.tags
   }
   ```

3. **Deploy:**
   ```bash
   terraform plan
   terraform apply
   ```

4. **Done!** Your new Lambda has auto-update enabled.

---

## 🔧 Troubleshooting

### Issue: "Error creating zip file"

**Solution:**
```bash
# Check if source file exists
ls backend/agentcore/tools/schema_tools/get_schema.py

# Ensure directory is writable
# Windows: Check folder permissions
# Linux/Mac: chmod +w backend/agentcore/tools/schema_tools/
```

### Issue: Lambda not updating

**Solution:**
```bash
# Force Terraform to refresh
terraform refresh

# Or taint the resource
terraform taint module.lambda_tools.aws_lambda_function.get_schema
terraform apply
```

### Issue: ZIP file conflicts

**Solution:**
```bash
# Delete all ZIP files and let Terraform recreate them
rm backend/agentcore/tools/**/*.zip
terraform plan
```

---

## 📚 Documentation

For more details, see:
- **`infrastructure/terraform/modules/lambda-tools/AUTO_UPDATE_MECHANISM.md`** - Complete technical documentation
- **`backend/agentcore/tools/README.md`** - Lambda tools overview

---

## ✨ Benefits Summary

### For Developers
- ✅ No manual packaging step
- ✅ Faster deployment cycle
- ✅ Less cognitive load
- ✅ Fewer errors

### For Operations
- ✅ Consistent deployment process
- ✅ Automatic hash tracking
- ✅ Better audit trail
- ✅ CI/CD friendly

### For the Team
- ✅ Standardized workflow
- ✅ Reduced onboarding time
- ✅ Better developer experience
- ✅ More time for actual coding

---

## 🎉 You're All Set!

The auto-update mechanism is now active. Just edit your Lambda functions and run `terraform apply` - everything else happens automatically!

**Next Steps:**
1. Try modifying a Lambda function
2. Run `terraform plan` to see the auto-detection
3. Deploy with `terraform apply`
4. Enjoy the streamlined workflow!

---

**Questions?** Check the detailed documentation in `AUTO_UPDATE_MECHANISM.md`
