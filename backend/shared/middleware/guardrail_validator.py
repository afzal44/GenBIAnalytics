"""
Pre-invocation Guardrail Validator
Validates requests before invoking Bedrock to save costs
"""
import re
from typing import Dict, Any, Tuple

class GuardrailValidator:
    """Client-side validation before LLM invocation"""
    
    # Blocked keywords that indicate non-analytics queries
    BLOCKED_KEYWORDS = [
        'joke', 'poem', 'story', 'recipe', 'weather',
        'horoscope', 'medical', 'legal advice', 'investment',
        'dating', 'relationship', 'personal advice'
    ]
    
    # SQL injection patterns
    SQL_INJECTION_PATTERNS = [
        r';\s*DROP\s+TABLE',
        r';\s*DROP\s+DATABASE',
        r';\s*DELETE\s+FROM',
        r';\s*TRUNCATE',
        r'--\s*$',
        r'/\*.*\*/',
        r'UNION\s+SELECT',
        r'xp_cmdshell',
        r'exec\s*\(',
    ]
    
    # Required analytics keywords (at least one must be present)
    ANALYTICS_KEYWORDS = [
        'data', 'table', 'query', 'sql', 'database', 'schema',
        'column', 'row', 'select', 'report', 'analytics',
        'metric', 'dashboard', 'chart', 'visualization',
        'count', 'sum', 'average', 'total', 'show', 'find',
        'list', 'get', 'fetch', 'retrieve'
    ]
    
    @staticmethod
    def validate_query(user_input: str) -> Tuple[bool, str]:
        """
        Validate user query before LLM invocation
        
        Returns:
            (is_valid, error_message)
        """
        user_input_lower = user_input.lower()
        
        # Check 1: Minimum length
        if len(user_input.strip()) < 3:
            return False, "Query too short. Please provide a meaningful question."
        
        # Check 2: Maximum length (cost control)
        if len(user_input) > 1000:
            return False, "Query too long. Please keep queries under 1000 characters."
        
        # Check 3: Block non-analytics queries
        for keyword in GuardrailValidator.BLOCKED_KEYWORDS:
            if keyword in user_input_lower:
                return False, f"This service is for data analytics queries only. '{keyword}' is not supported."
        
        # Check 4: SQL injection detection
        for pattern in GuardrailValidator.SQL_INJECTION_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return False, "Query contains potentially harmful SQL patterns and was blocked."
        
        # Check 5: Must contain analytics-related keywords
        has_analytics_keyword = any(
            keyword in user_input_lower 
            for keyword in GuardrailValidator.ANALYTICS_KEYWORDS
        )
        
        if not has_analytics_keyword:
            return False, "Query doesn't appear to be data analytics related. Please ask about your data, tables, or metrics."
        
        # Check 6: Block code generation requests
        code_patterns = [
            r'write\s+(a\s+)?python',
            r'create\s+(a\s+)?react',
            r'build\s+(a\s+)?app',
            r'generate\s+(a\s+)?script',
            r'make\s+(a\s+)?website'
        ]
        
        for pattern in code_patterns:
            if re.search(pattern, user_input_lower):
                return False, "This service generates SQL queries only, not application code."
        
        return True, ""
    
    @staticmethod
    def estimate_token_count(text: str) -> int:
        """Rough token estimation (1 token ≈ 4 characters)"""
        return len(text) // 4
    
    @staticmethod
    def should_invoke_llm(user_input: str, max_tokens: int = 500) -> Tuple[bool, str]:
        """
        Determine if LLM invocation is necessary
        
        Returns:
            (should_invoke, reason)
        """
        # Validate first
        is_valid, error = GuardrailValidator.validate_query(user_input)
        if not is_valid:
            return False, error
        
        # Check token budget
        estimated_tokens = GuardrailValidator.estimate_token_count(user_input)
        if estimated_tokens > max_tokens:
            return False, f"Query too complex ({estimated_tokens} tokens). Please simplify."
        
        # Check for simple cached responses
        simple_queries = {
            'help': "I can help you query your data. Ask questions like 'Show me sales data' or 'What tables are available?'",
            'hello': "Hello! I'm your data analytics assistant. Ask me about your data, tables, or metrics.",
            'hi': "Hi! I can help you analyze your data. What would you like to know?"
        }
        
        user_input_lower = user_input.lower().strip()
        if user_input_lower in simple_queries:
            return False, simple_queries[user_input_lower]
        
        return True, ""


def validate_request_middleware(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Middleware to validate requests before AgentCore invocation
    Use in Lambda functions
    """
    user_input = event.get('query', event.get('input_text', ''))
    
    # Validate
    is_valid, error_message = GuardrailValidator.validate_query(user_input)
    
    if not is_valid:
        return {
            'statusCode': 400,
            'body': {
                'error': 'GUARDRAIL_BLOCKED',
                'message': error_message,
                'blocked_by': 'pre_invocation_validator'
            }
        }
    
    # Check if LLM invocation needed
    should_invoke, reason = GuardrailValidator.should_invoke_llm(user_input)
    
    if not should_invoke:
        return {
            'statusCode': 200,
            'body': {
                'response': reason,
                'cached': True,
                'cost': 0
            }
        }
    
    # Proceed with LLM invocation
    return None  # None means validation passed
