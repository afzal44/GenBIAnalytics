"""
MCP Tool: Get Schema
Retrieves database schema and metadata for query generation
"""
import json
import boto3
from typing import Dict, Any

# AWS clients
glue = boto3.client('glue')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Get schema metadata for specified tables
    
    Args:
        event: {
            "tenant_id": "tenant_123",
            "database": "qloudx_analytics",
            "tables": ["sales", "customers"] or "all"
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "tables": [...],
                "relationships": [...],
                "business_context": {...}
            }
        }
    """
    try:
        tenant_id = event.get('tenant_id')
        database = event.get('database', 'qloudx_analytics')
        requested_tables = event.get('tables', 'all')
        
        # Get from DynamoDB cache first (fast path)
        metadata_table = dynamodb.Table('qloudx-metadata-cache')
        
        if requested_tables == 'all':
            # Get all tables for tenant
            response = metadata_table.query(
                KeyConditionExpression='tenant_id = :tid',
                ExpressionAttributeValues={':tid': tenant_id}
            )
            cached_schemas = response.get('Items', [])
        else:
            # Get specific tables
            cached_schemas = []
            for table_name in requested_tables:
                response = metadata_table.get_item(
                    Key={
                        'table_id': f"{tenant_id}#{table_name}",
                        'tenant_id': tenant_id
                    }
                )
                if 'Item' in response:
                    cached_schemas.append(response['Item'])
        
        # If cache miss, fetch from Glue
        if not cached_schemas:
            cached_schemas = fetch_from_glue(tenant_id, database, requested_tables)
        
        # Format response
        formatted_schemas = format_schemas(cached_schemas)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'tables': formatted_schemas,
                'cache_hit': len(cached_schemas) > 0,
                'tenant_id': tenant_id
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Failed to retrieve schema'
            })
        }


def fetch_from_glue(tenant_id: str, database: str, tables: Any) -> list:
    """Fetch schema from Glue Data Catalog"""
    schemas = []
    
    if tables == 'all':
        response = glue.get_tables(DatabaseName=database)
        table_list = [t['Name'] for t in response['TableList']]
    else:
        table_list = tables
    
    for table_name in table_list:
        table = glue.get_table(DatabaseName=database, Name=table_name)
        schemas.append(table['Table'])
    
    return schemas


def format_schemas(schemas: list) -> list:
    """Format schemas for agent consumption"""
    formatted = []
    
    for schema in schemas:
        formatted.append({
            'table_name': schema.get('Name', schema.get('table_name')),
            'columns': [
                {
                    'name': col.get('Name', col.get('name')),
                    'type': col.get('Type', col.get('type')),
                    'description': col.get('Comment', col.get('description', '')),
                    'is_partition': col.get('is_partition', False),
                    'is_categorical': col.get('is_categorical', False),
                    'sample_values': col.get('top_values', [])
                }
                for col in schema.get('StorageDescriptor', {}).get('Columns', schema.get('columns', []))
            ],
            'description': schema.get('Description', schema.get('business_context', {}).get('description', '')),
            'row_count': schema.get('Parameters', {}).get('row_count', schema.get('row_count', 0)),
            'partitions': schema.get('PartitionKeys', schema.get('partition_keys', []))
        })
    
    return formatted
