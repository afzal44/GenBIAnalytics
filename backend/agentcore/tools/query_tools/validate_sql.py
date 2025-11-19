"""
MCP Tool: Validate SQL
Validates SQL syntax using Athena EXPLAIN without executing
"""
import json
import boto3
from typing import Dict, Any

athena = boto3.client('athena')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Validate SQL query syntax
    
    Args:
        event: {
            "tenant_id": "tenant_123",
            "sql": "SELECT ...",
            "database": "qloudx_analytics"
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "valid": true,
                "errors": [],
                "warnings": [],
                "estimated_scan_gb": 0.5
            }
        }
    """
    try:
        tenant_id = event['tenant_id']
        sql = event['sql']
        database = event.get('database', 'qloudx_analytics')
        
        # Use EXPLAIN to validate without execution
        explain_sql = f"EXPLAIN {sql}"
        
        response = athena.start_query_execution(
            QueryString=explain_sql,
            QueryExecutionContext={'Database': database},
            WorkGroup='shared-workgroup',
            ResultConfiguration={
                'OutputLocation': f's3://qloudx-results/{tenant_id}/validation/'
            }
        )
        
        query_id = response['QueryExecutionId']
        
        # Wait for validation
        status = wait_for_validation(query_id)
        
        if status['State'] == 'SUCCEEDED':
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'valid': True,
                    'errors': [],
                    'warnings': [],
                    'message': 'SQL syntax is valid'
                })
            }
        else:
            error_msg = status.get('StateChangeReason', 'Unknown error')
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'valid': False,
                    'errors': [parse_error(error_msg)],
                    'warnings': [],
                    'message': 'SQL validation failed'
                })
            }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Validation service error'
            })
        }


def wait_for_validation(query_id: str, max_wait: int = 30) -> Dict:
    """Wait for EXPLAIN query to complete"""
    import time
    elapsed = 0
    
    while elapsed < max_wait:
        response = athena.get_query_execution(QueryExecutionId=query_id)
        status = response['QueryExecution']['Status']
        
        if status['State'] in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
            return status
        
        time.sleep(1)
        elapsed += 1
    
    return {'State': 'TIMEOUT'}


def parse_error(error_msg: str) -> Dict:
    """Parse Athena error message"""
    return {
        'type': 'SYNTAX_ERROR',
        'message': error_msg,
        'suggestion': 'Check column names, table names, and SQL syntax'
    }
