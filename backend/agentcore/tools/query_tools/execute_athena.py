"""
MCP Tool: Execute Athena Query
Executes SQL queries on Amazon Athena with cost tracking
"""
import json
import time
import boto3
from typing import Dict, Any

athena = boto3.client('athena')
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Execute SQL query on Athena
    
    Args:
        event: {
            "tenant_id": "tenant_123",
            "user_id": "user_789",
            "sql": "SELECT ...",
            "database": "qloudx_analytics",
            "workgroup": "shared-workgroup",
            "max_results": 1000
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "results": [...],
                "columns": [...],
                "row_count": 100,
                "data_scanned_bytes": 524288,
                "execution_time_ms": 1234,
                "cost_usd": 0.0025
            }
        }
    """
    try:
        tenant_id = event['tenant_id']
        user_id = event.get('user_id', 'system')
        sql = event['sql']
        database = event.get('database', 'qloudx_analytics')
        workgroup = event.get('workgroup', 'shared-workgroup')
        max_results = event.get('max_results', 1000)
        
        # Inject tenant isolation for pooled model
        if 'WHERE' in sql.upper():
            sql = sql.replace('WHERE', f"WHERE tenant_id = '{tenant_id}' AND", 1)
        else:
            sql = sql.replace('FROM', f"FROM (SELECT * FROM {{table}} WHERE tenant_id = '{tenant_id}')", 1)
        
        # Start query execution
        start_time = time.time()
        
        response = athena.start_query_execution(
            QueryString=sql,
            QueryExecutionContext={'Database': database},
            WorkGroup=workgroup,
            ResultConfiguration={
                'OutputLocation': f's3://qloudx-results/{tenant_id}/'
            }
        )
        
        query_execution_id = response['QueryExecutionId']
        
        # Wait for completion
        status = wait_for_query(query_execution_id)
        
        if status['State'] != 'SUCCEEDED':
            raise Exception(f"Query failed: {status.get('StateChangeReason', 'Unknown error')}")
        
        # Get results
        results = get_query_results(query_execution_id, max_results)
        
        # Calculate metrics
        execution_time_ms = int((time.time() - start_time) * 1000)
        data_scanned_bytes = status['Statistics'].get('DataScannedInBytes', 0)
        cost_usd = calculate_cost(data_scanned_bytes)
        
        # Log usage
        log_usage(tenant_id, user_id, query_execution_id, sql, data_scanned_bytes, cost_usd)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'results': results['rows'],
                'columns': results['columns'],
                'row_count': len(results['rows']),
                'data_scanned_bytes': data_scanned_bytes,
                'execution_time_ms': execution_time_ms,
                'cost_usd': round(cost_usd, 6),
                'query_id': query_execution_id
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Query execution failed'
            })
        }


def wait_for_query(query_execution_id: str, max_wait: int = 300) -> Dict:
    """Wait for query to complete"""
    elapsed = 0
    while elapsed < max_wait:
        response = athena.get_query_execution(QueryExecutionId=query_execution_id)
        status = response['QueryExecution']['Status']
        
        if status['State'] in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
            return response['QueryExecution']
        
        time.sleep(2)
        elapsed += 2
    
    raise TimeoutError('Query execution timeout')


def get_query_results(query_execution_id: str, max_results: int) -> Dict:
    """Fetch query results"""
    response = athena.get_query_results(
        QueryExecutionId=query_execution_id,
        MaxResults=max_results
    )
    
    # Parse results
    result_set = response['ResultSet']
    columns = [col['Name'] for col in result_set['ResultSetMetadata']['ColumnInfo']]
    
    rows = []
    for row in result_set['Rows'][1:]:  # Skip header
        rows.append([field.get('VarCharValue', '') for field in row['Data']])
    
    return {'columns': columns, 'rows': rows}


def calculate_cost(data_scanned_bytes: int) -> float:
    """Calculate Athena cost ($5 per TB scanned)"""
    tb_scanned = data_scanned_bytes / (1024 ** 4)
    return tb_scanned * 5.0


def log_usage(tenant_id: str, user_id: str, query_id: str, sql: str, 
              data_scanned: int, cost: float):
    """Log usage for chargeback"""
    table = dynamodb.Table('qloudx-usage-logs')
    
    table.put_item(Item={
        'tenant_id': tenant_id,
        'timestamp': int(time.time()),
        'query_id': query_id,
        'user_id': user_id,
        'sql': sql[:500],  # Truncate long queries
        'data_scanned_bytes': data_scanned,
        'athena_cost_usd': cost
    })
