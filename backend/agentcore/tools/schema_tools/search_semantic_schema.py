"""
MCP Tool: Search Semantic Schema
Search schema using natural language for intelligent query planning
"""
import json
import boto3
from typing import Dict, Any, List

bedrock_agent = boto3.client('bedrock-agent')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Search semantic schema using natural language
    
    Args:
        event: {
            "tenant_id": "tenant_123",
            "connection_name": "athena",
            "query": "find customer revenue data",
            "top_k": 10
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "results": [
                    {
                        "type": "table|column|relationship",
                        "table_name": "customers",
                        "content": "...",
                        "score": 0.95,
                        "metadata": {...}
                    }
                ],
                "relevant_tables": ["customers", "orders"],
                "relevant_columns": ["customer_id", "revenue"],
                "suggested_joins": [...]
            }
        }
    """
    try:
        tenant_id = event['tenant_id']
        connection_name = event.get('connection_name', 'athena')
        query = event['query']
        top_k = event.get('top_k', 10)
        
        # Get Knowledge Base ID for tenant
        kb_id = get_kb_id(tenant_id, connection_name)
        
        if not kb_id:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'error': 'Semantic embeddings not found',
                    'message': 'Please run schema enrichment first'
                })
            }
        
        # Search semantic schema
        results = search_knowledge_base(kb_id, query, top_k)
        
        # Analyze and structure results
        structured_results = structure_search_results(results)
        
        return {
            'statusCode': 200,
            'body': json.dumps(structured_results)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Semantic search failed'
            })
        }


def get_kb_id(tenant_id: str, connection_name: str) -> str:
    """Get Knowledge Base ID from DynamoDB"""
    table = dynamodb.Table('qloudx-metadata-cache')
    
    response = table.get_item(
        Key={
            'table_id': f"{tenant_id}#semantic_kb",
            'tenant_id': tenant_id
        }
    )
    
    if 'Item' in response:
        return response['Item'].get('knowledge_base_id')
    return None


def search_knowledge_base(kb_id: str, query: str, top_k: int) -> List[Dict]:
    """Search Bedrock Knowledge Base"""
    response = bedrock_agent.retrieve(
        knowledgeBaseId=kb_id,
        retrievalQuery={'text': query},
        retrievalConfiguration={
            'vectorSearchConfiguration': {
                'numberOfResults': top_k
            }
        }
    )
    
    results = []
    for item in response.get('retrievalResults', []):
        results.append({
            'content': item['content']['text'],
            'metadata': item.get('metadata', {}),
            'score': item.get('score', 0)
        })
    
    return results


def structure_search_results(results: List[Dict]) -> Dict[str, Any]:
    """Structure search results for query planning"""
    relevant_tables = set()
    relevant_columns = {}
    suggested_joins = []
    structured_items = []
    
    for result in results:
        metadata = result['metadata']
        embedding_type = metadata.get('embedding_type', 'unknown')
        
        # Extract table information
        if 'table_name' in metadata:
            table_name = metadata['table_name']
            relevant_tables.add(table_name)
            
            # Extract column information
            if embedding_type == 'column_level' and 'column_name' in metadata:
                if table_name not in relevant_columns:
                    relevant_columns[table_name] = []
                
                relevant_columns[table_name].append({
                    'column_name': metadata['column_name'],
                    'alias_name': metadata.get('alias_name', metadata['column_name']),
                    'data_type': metadata.get('data_type', 'unknown'),
                    'score': result['score']
                })
            
            # Extract relationship information
            elif embedding_type == 'relationship_level':
                suggested_joins.append({
                    'source_table': metadata.get('source_table'),
                    'target_table': metadata.get('target_table'),
                    'source_column': metadata.get('source_column'),
                    'target_column': metadata.get('target_column'),
                    'score': result['score']
                })
        
        structured_items.append({
            'type': embedding_type,
            'content': result['content'],
            'metadata': metadata,
            'score': result['score']
        })
    
    return {
        'results': structured_items,
        'relevant_tables': list(relevant_tables),
        'relevant_columns': relevant_columns,
        'suggested_joins': suggested_joins,
        'total_results': len(results)
    }
