"""
Shared configuration settings for QloudX Analytics
"""
import os
from typing import Dict, Any

class Settings:
    """Application settings"""
    
    # Environment
    ENVIRONMENT = os.getenv('ENVIRONMENT', 'dev')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    
    # AgentCore
    ORCHESTRATOR_AGENT_ID = os.getenv('ORCHESTRATOR_AGENT_ID')
    SQL_GENERATOR_AGENT_ID = os.getenv('SQL_GENERATOR_AGENT_ID')
    
    # Storage
    DATA_LAKE_BUCKET = os.getenv('DATA_LAKE_BUCKET')
    RESULTS_BUCKET = os.getenv('RESULTS_BUCKET')
    GLUE_DATABASE = os.getenv('GLUE_DATABASE', 'qloudx_analytics')
    ATHENA_WORKGROUP = os.getenv('ATHENA_WORKGROUP', 'shared-workgroup')
    
    # DynamoDB Tables
    METADATA_TABLE = os.getenv('METADATA_TABLE')
    USAGE_LOGS_TABLE = os.getenv('USAGE_LOGS_TABLE')
    AGENT_MEMORY_TABLE = os.getenv('AGENT_MEMORY_TABLE')
    
    # Cognito
    USER_POOL_ID = os.getenv('USER_POOL_ID')
    USER_POOL_CLIENT_ID = os.getenv('USER_POOL_CLIENT_ID')
    
    # Cost Configuration
    ATHENA_COST_PER_TB = 5.0  # $5 per TB scanned
    BEDROCK_HAIKU_INPUT_COST = 0.00025  # per 1K tokens
    BEDROCK_HAIKU_OUTPUT_COST = 0.00125
    BEDROCK_SONNET_INPUT_COST = 0.003
    BEDROCK_SONNET_OUTPUT_COST = 0.015
    
    # Query Limits
    MAX_QUERY_RESULTS = 10000
    QUERY_TIMEOUT_SECONDS = 300
    MAX_DATA_SCAN_GB = 100
    
    # Cache Configuration
    CACHE_TTL_SECONDS = 3600  # 1 hour
    SEMANTIC_CACHE_ENABLED = True
    
    @classmethod
    def get_all(cls) -> Dict[str, Any]:
        """Get all settings as dictionary"""
        return {
            key: value for key, value in cls.__dict__.items()
            if not key.startswith('_') and key.isupper()
        }

settings = Settings()
