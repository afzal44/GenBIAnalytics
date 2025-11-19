#!/usr/bin/env python3
"""
Upload sample data to QloudX Analytics for testing
"""
import boto3
import pandas as pd
import json
from datetime import datetime, timedelta
import random

def create_sample_sales_data():
    """Create sample sales data"""
    # Generate sample data
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    data = []
    regions = ['North', 'South', 'East', 'West']
    products = ['Product A', 'Product B', 'Product C', 'Product D', 'Product E']
    
    for i in range(1000):
        date = start_date + timedelta(days=random.randint(0, 365))
        data.append({
            'order_id': f'ORD-{i+1:04d}',
            'date': date.strftime('%Y-%m-%d'),
            'region': random.choice(regions),
            'product': random.choice(products),
            'quantity': random.randint(1, 100),
            'unit_price': round(random.uniform(10, 500), 2),
            'total_amount': 0  # Will calculate below
        })
    
    # Calculate total amount
    for row in data:
        row['total_amount'] = round(row['quantity'] * row['unit_price'], 2)
    
    return pd.DataFrame(data)

def upload_to_s3(df, bucket_name, tenant_id='demo-tenant'):
    """Upload DataFrame to S3 as Parquet"""
    s3 = boto3.client('s3')
    
    # Convert to Parquet
    parquet_buffer = df.to_parquet(index=False)
    
    # Upload to S3
    key = f'tenants/{tenant_id}/sales/year=2024/month=01/sales_data.parquet'
    
    try:
        s3.put_object(
            Bucket=bucket_name,
            Key=key,
            Body=parquet_buffer,
            ContentType='application/octet-stream'
        )
        print(f"✅ Uploaded sample data to s3://{bucket_name}/{key}")
        return True
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return False

def create_tenant_metadata(tenant_id='demo-tenant'):
    """Create tenant metadata in DynamoDB"""
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    
    try:
        table = dynamodb.Table('qloudx-metadata-cache-dev')
        
        table.put_item(Item={
            'tenant_id': tenant_id,
            'tenant_name': 'Demo Tenant',
            'tier': 'starter',
            'isolation_model': 'pool',
            's3_path': f's3://qloudx-data-lake-dev/tenants/{tenant_id}/',
            'athena_workgroup': 'shared-workgroup-dev',
            'quotas': {
                'max_queries_per_day': 100,
                'max_data_scan_gb': 10
            },
            'created_at': datetime.now().isoformat(),
            'status': 'active'
        })
        
        print(f"✅ Created tenant metadata for {tenant_id}")
        return True
    except Exception as e:
        print(f"❌ Failed to create tenant metadata: {e}")
        return False

def run_glue_crawler():
    """Run Glue crawler to discover schema"""
    glue = boto3.client('glue', region_name='us-east-1')
    
    try:
        glue.start_crawler(Name='qloudx-analytics-crawler-dev')
        print("✅ Started Glue crawler to discover schema")
        print("   Wait 2-3 minutes for crawler to complete")
        return True
    except Exception as e:
        print(f"❌ Failed to start crawler: {e}")
        return False

def get_data_lake_bucket():
    """Get data lake bucket name from Terraform output"""
    import subprocess
    import os
    
    try:
        # Change to terraform directory
        terraform_dir = 'infrastructure/terraform/environments/dev'
        original_dir = os.getcwd()
        os.chdir(terraform_dir)
        
        # Get bucket name
        result = subprocess.run(
            ['terraform', 'output', '-raw', 'data_lake_bucket'],
            capture_output=True,
            text=True
        )
        
        os.chdir(original_dir)
        
        if result.returncode == 0:
            bucket_name = result.stdout.strip()
            print(f"✅ Found data lake bucket: {bucket_name}")
            return bucket_name
        else:
            print("❌ Could not get bucket name from Terraform")
            return None
    except Exception as e:
        print(f"❌ Error getting bucket name: {e}")
        return None

def main():
    """Main function to upload sample data"""
    print("🚀 QloudX Analytics Sample Data Upload\n")
    
    # Get bucket name
    bucket_name = get_data_lake_bucket()
    if not bucket_name:
        print("Please provide bucket name manually:")
        bucket_name = input("Data lake bucket name: ")
    
    # Create sample data
    print("📊 Creating sample sales data...")
    df = create_sample_sales_data()
    print(f"   Generated {len(df)} sample records")
    
    # Upload to S3
    print("\n📤 Uploading to S3...")
    upload_success = upload_to_s3(df, bucket_name)
    
    # Create tenant metadata
    print("\n👤 Creating tenant metadata...")
    metadata_success = create_tenant_metadata()
    
    # Run Glue crawler
    print("\n🔍 Running Glue crawler...")
    crawler_success = run_glue_crawler()
    
    # Summary
    print("\n" + "="*50)
    print("📊 UPLOAD RESULTS")
    print("="*50)
    
    results = [
        ("Sample Data Upload", upload_success),
        ("Tenant Metadata", metadata_success),
        ("Glue Crawler", crawler_success)
    ]
    
    for task, success in results:
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{status} {task}")
    
    if all(success for _, success in results):
        print("\n🎉 Sample data setup complete!")
        print("\nNext steps:")
        print("1. Wait 2-3 minutes for Glue crawler to complete")
        print("2. Test queries: 'Show me total sales by region'")
        print("3. Check Athena console for 'sales' table")
    else:
        print("\n⚠️  Some steps failed. Check the logs above.")

if __name__ == "__main__":
    main()