"""
MCP Tool: Get Query Examples
Returns relevant few-shot examples based on pattern type
"""
import json
from typing import Dict, Any

# Load query patterns
with open('/opt/query_patterns.json', 'r') as f:
    QUERY_PATTERNS = json.load(f)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Get relevant query examples for few-shot learning
    
    Args:
        event: {
            "pattern_type": "TOP_N",
            "max_examples": 3
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "examples": [
                    {
                        "nl": "top 10 customers by revenue",
                        "sql": "SELECT ..."
                    }
                ],
                "template": "SELECT ... ORDER BY ... LIMIT ...",
                "rules": ["Use proper JOINs", "Add LIMIT clause"]
            }
        }
    """
    try:
        pattern_type = event.get('pattern_type', 'AGGREGATION').lower()
        max_examples = event.get('max_examples', 3)
        
        # Get pattern info
        pattern_info = QUERY_PATTERNS['patterns'].get(pattern_type, {})
        
        if not pattern_info:
            # Fallback to aggregation
            pattern_info = QUERY_PATTERNS['patterns']['aggregation']
        
        examples = pattern_info.get('examples', [])[:max_examples]
        template = pattern_info.get('template', '')
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'examples': examples,
                'template': template,
                'rules': QUERY_PATTERNS.get('sql_rules', [])
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Failed to get query examples'
            })
        }
