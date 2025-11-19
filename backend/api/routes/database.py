"""Database configuration Lambda handler"""
import json
import os
from typing import Dict, Any
from database.handler_factory import connection_manager, DatabaseHandlerFactory

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Route handler for database endpoints"""
    path = event.get('path', '')
    method = event.get('httpMethod', '')
    
    if path.endswith('/connect') and method == 'POST':
        return connect_database(event)
    elif path.endswith('/schema') and method == 'GET':
        return get_schema(event)
    elif path.endswith('/test') and method == 'POST':
        return test_connection(event)
    
    return {
        'statusCode': 404,
        'body': json.dumps({'error': 'Not found'})
    }

def connect_database(event: Dict[str, Any]) -> Dict[str, Any]:
    """Connect to database and save configuration"""
    try:
        body = json.loads(event.get('body', '{}'))
        tenant_id = get_tenant_id(event)
        
        db_type = body.get('db_type')
        config = {k: v for k, v in body.items() if k != 'db_type'}
        
        # Establish connection
        connection_manager.connect(tenant_id, db_type, **config)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'status': 'connected',
                'db_type': db_type,
                'message': f'Successfully connected to {db_type}'
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def get_schema(event: Dict[str, Any]) -> Dict[str, Any]:
    """Get database schema"""
    try:
        tenant_id = get_tenant_id(event)
        params = event.get('queryStringParameters', {})
        db_type = params.get('db_type', 'athena')
        
        handler = connection_manager.get_handler(tenant_id, db_type)
        schema = handler.get_schema()
        
        return {
            'statusCode': 200,
            'body': json.dumps(schema)
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def test_connection(event: Dict[str, Any]) -> Dict[str, Any]:
    """Test database connection without saving"""
    try:
        body = json.loads(event.get('body', '{}'))
        db_type = body.get('db_type')
        config = {k: v for k, v in body.items() if k != 'db_type'}
        
        # Create temporary handler
        handler = DatabaseHandlerFactory.create_handler(db_type)
        handler.connect(**config)
        result = handler.test_connection()
        handler.close()
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': str(e)})
        }

def get_tenant_id(event: Dict[str, Any]) -> str:
    """Extract tenant ID from JWT token"""
    # In production, decode JWT from Authorization header
    # For now, return from query params or default
    params = event.get('queryStringParameters', {})
    return params.get('tenant_id', 'default_tenant')
