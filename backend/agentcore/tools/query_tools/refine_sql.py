"""
MCP Tool: Refine SQL
Fixes SQL based on validation errors
"""
import json
import boto3
from typing import Dict, Any

bedrock_runtime = boto3.client('bedrock-runtime')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Refine SQL query based on validation error
    
    Args:
        event: {
            "original_query": "show me top customers",
            "sql": "SELECT * FROM customer ORDER BY revenue",
            "error": "column 'revenue' does not exist",
            "schema_context": {...}
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "refined_sql": "SELECT ...",
                "changes_made": "Changed 'revenue' to 'total_amount'",
                "confidence": 0.85
            }
        }
    """
    try:
        original_query = event['original_query']
        sql = event['sql']
        error = event['error']
        schema_context = event.get('schema_context', {})
        
        # Build refinement prompt
        prompt = f"""The following SQL query has an error:

SQL: {sql}
Error: {error}

Original question: {original_query}

Available schema:
{json.dumps(schema_context, indent=2)}

Fix the SQL query to resolve the error. Return ONLY the corrected SQL query without explanations."""
        
        # Call Bedrock
        response = bedrock_runtime.invoke_model(
            modelId='anthropic.claude-3-haiku-20240307-v1:0',
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        refined_sql = result['content'][0]['text'].strip()
        
        # Clean SQL
        refined_sql = refined_sql.replace('```sql', '').replace('```', '').strip()
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'refined_sql': refined_sql,
                'changes_made': f"Fixed error: {error}",
                'confidence': 0.8
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'SQL refinement failed'
            })
        }
