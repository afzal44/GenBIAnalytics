"""
Cognito Authentication Routes
Handles login, token refresh, logout, and user info
"""
import json
import boto3
import os
from typing import Dict, Any

cognito_client = boto3.client('cognito-idp')
USER_POOL_ID = os.environ['COGNITO_USER_POOL_ID']
CLIENT_ID = os.environ['COGNITO_CLIENT_ID']

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Route handler for auth endpoints"""
    path = event.get('path', '')
    method = event.get('httpMethod', '')
    
    if path.endswith('/login') and method == 'POST':
        return login(event)
    elif path.endswith('/refresh') and method == 'POST':
        return refresh_token(event)
    elif path.endswith('/logout') and method == 'POST':
        return logout(event)
    elif path.endswith('/me') and method == 'GET':
        return get_user_info(event)
    
    return {
        'statusCode': 404,
        'body': json.dumps({'error': 'Not found'})
    }

def login(event: Dict[str, Any]) -> Dict[str, Any]:
    """Authenticate user with Cognito"""
    try:
        body = json.loads(event.get('body', '{}'))
        username = body.get('username')
        password = body.get('password')
        
        response = cognito_client.initiate_auth(
            ClientId=CLIENT_ID,
            AuthFlow='USER_PASSWORD_AUTH',
            AuthParameters={
                'USERNAME': username,
                'PASSWORD': password
            }
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'access_token': response['AuthenticationResult']['AccessToken'],
                'id_token': response['AuthenticationResult']['IdToken'],
                'refresh_token': response['AuthenticationResult']['RefreshToken'],
                'expires_in': response['AuthenticationResult']['ExpiresIn']
            })
        }
    except cognito_client.exceptions.NotAuthorizedException:
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid credentials'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def refresh_token(event: Dict[str, Any]) -> Dict[str, Any]:
    """Refresh access token using refresh token"""
    try:
        body = json.loads(event.get('body', '{}'))
        refresh_token = body.get('refresh_token')
        
        response = cognito_client.initiate_auth(
            ClientId=CLIENT_ID,
            AuthFlow='REFRESH_TOKEN_AUTH',
            AuthParameters={
                'REFRESH_TOKEN': refresh_token
            }
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'access_token': response['AuthenticationResult']['AccessToken'],
                'id_token': response['AuthenticationResult']['IdToken'],
                'expires_in': response['AuthenticationResult']['ExpiresIn']
            })
        }
    except Exception as e:
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid refresh token'})
        }

def logout(event: Dict[str, Any]) -> Dict[str, Any]:
    """Logout user (global sign out)"""
    try:
        access_token = event['headers'].get('Authorization', '').replace('Bearer ', '')
        
        cognito_client.global_sign_out(
            AccessToken=access_token
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Logged out successfully'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def get_user_info(event: Dict[str, Any]) -> Dict[str, Any]:
    """Get current user information from Cognito"""
    try:
        access_token = event['headers'].get('Authorization', '').replace('Bearer ', '')
        
        response = cognito_client.get_user(
            AccessToken=access_token
        )
        
        user_attributes = {attr['Name']: attr['Value'] for attr in response['UserAttributes']}
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'username': response['Username'],
                'email': user_attributes.get('email'),
                'email_verified': user_attributes.get('email_verified') == 'true',
                'sub': user_attributes.get('sub')
            })
        }
    except Exception as e:
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid token'})
        }
