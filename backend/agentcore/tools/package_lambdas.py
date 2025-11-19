#!/usr/bin/env python3
"""
Package Lambda functions into ZIP files for Terraform deployment
"""
import os
import zipfile
from pathlib import Path

def create_lambda_zip(source_file, output_zip, include_files=None):
    """
    Create a ZIP file for Lambda deployment
    
    Args:
        source_file: Main Python file to include
        output_zip: Output ZIP file path
        include_files: Additional files to include (optional)
    """
    # Ensure output directory exists
    output_path = Path(output_zip)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create ZIP file
    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add main source file
        zipf.write(source_file, os.path.basename(source_file))
        print(f"  Added: {os.path.basename(source_file)}")
        
        # Add additional files if specified
        if include_files:
            for file in include_files:
                if os.path.exists(file):
                    zipf.write(file, os.path.basename(file))
                    print(f"  Added: {os.path.basename(file)}")
    
    print(f"✓ Created: {output_zip}")
    print(f"  Size: {os.path.getsize(output_zip):,} bytes\n")

def main():
    # Get the script directory
    script_dir = Path(__file__).parent
    
    print("=" * 60)
    print("Lambda Function Packaging Script")
    print("=" * 60)
    print()
    
    # Define Lambda functions to package
    lambda_functions = [
        {
            'name': 'execute_athena',
            'source': script_dir / 'query_tools' / 'execute_athena.py',
            'output': script_dir / 'query_tools' / 'execute_athena.zip',
            'includes': []
        },
        {
            'name': 'validate_sql',
            'source': script_dir / 'query_tools' / 'validate_sql.py',
            'output': script_dir / 'query_tools' / 'validate_sql.zip',
            'includes': []
        },
        {
            'name': 'get_schema',
            'source': script_dir / 'schema_tools' / 'get_schema.py',
            'output': script_dir / 'schema_tools' / 'get_schema.zip',
            'includes': []
        },
        {
            'name': 'search_semantic_schema',
            'source': script_dir / 'schema_tools' / 'search_semantic_schema.py',
            'output': script_dir / 'schema_tools' / 'search_semantic_schema.zip',
            'includes': []
        },
        {
            'name': 'enrich_schema',
            'source': script_dir / 'schema_tools' / 'enrich_schema.py',
            'output': script_dir / 'schema_tools' / 'enrich_schema.zip',
            'includes': []
        }
    ]
    
    # Package each Lambda function
    success_count = 0
    error_count = 0
    
    for func in lambda_functions:
        print(f"Packaging: {func['name']}")
        print(f"  Source: {func['source']}")
        
        if not func['source'].exists():
            print(f"  ✗ ERROR: Source file not found!")
            error_count += 1
            print()
            continue
        
        try:
            create_lambda_zip(
                str(func['source']),
                str(func['output']),
                func['includes']
            )
            success_count += 1
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            error_count += 1
            print()
    
    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"✓ Successfully packaged: {success_count}")
    if error_count > 0:
        print(f"✗ Errors: {error_count}")
    print()
    print("Lambda ZIP files are ready for Terraform deployment!")
    print()

if __name__ == '__main__':
    main()
