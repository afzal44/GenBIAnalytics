"""
MCP Tool: Enrich Schema with Semantic Embeddings
Builds semantic understanding of database schema for query planning
"""
import json
import boto3
from typing import Dict, Any
from semantic_schema_builder import SemanticSchemaBuilder

glue = boto3.client('glue')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Build semantic embeddings for database schema
    
    Args:
        event: {
            "tenant_id": "tenant_123",
            "connection_name": "athena",
            "database": "qloudx_analytics",
            "force_rebuild": false
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "knowledge_base_id": "kb-xxx",
                "embeddings_count": 150,
                "tables_processed": 10,
                "status": "completed"
            }
        }
    """
    try:
        tenant_id = event['tenant_id']
        connection_name = event.get('connection_name', 'athena')
        database = event.get('database', 'qloudx_analytics')
        force_rebuild = event.get('force_rebuild', False)
        
        # Get schema info from Glue
        schema_info = get_schema_from_glue(database)
        
        # Initialize semantic builder
        builder = SemanticSchemaBuilder(tenant_id, connection_name)
        
        # Build semantic embeddings
        result = builder.build_semantic_schema(
            schema_info=schema_info,
            force_rebuild=force_rebuild
        )
        
        # Store KB ID in DynamoDB for future reference
        if result['status'] == 'completed':
            store_kb_reference(tenant_id, connection_name, result['knowledge_base_id'])
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Failed to build semantic schema'
            })
        }


def get_schema_from_glue(database: str) -> Dict[str, Any]:
    """Fetch schema information from Glue"""
    schema_info = {}
    
    response = glue.get_tables(DatabaseName=database)
    
    for table in response['TableList']:
        table_name = table['Name']
        
        columns = []
        for col in table['StorageDescriptor']['Columns']:
            columns.append({
                'name': col['Name'],
                'type': col['Type'],
                'nullable': True,
                'comment': col.get('Comment', '')
            })
        
        # Get foreign keys if available
        foreign_keys = []
        for fk in table.get('Parameters', {}).get('foreign_keys', []):
            foreign_keys.append(fk)
        
        schema_info[table_name] = {
            'columns': columns,
            'foreign_keys': foreign_keys,
            'description': table.get('Description', '')
        }
    
    return schema_info


def store_kb_reference(tenant_id: str, connection_name: str, kb_id: str):
    """Store Knowledge Base ID for tenant"""
    table = dynamodb.Table('qloudx-metadata-cache')
    
    table.put_item(Item={
        'table_id': f"{tenant_id}#semantic_kb",
        'tenant_id': tenant_id,
        'connection_name': connection_name,
        'knowledge_base_id': kb_id,
        'created_at': str(datetime.now()),
        'type': 'semantic_embeddings'
    })
