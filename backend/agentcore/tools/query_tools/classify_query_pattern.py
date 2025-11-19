"""
MCP Tool: Classify Query Pattern
Identifies query pattern type for better SQL generation
"""
import json
from typing import Dict, Any

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Classify natural language query into pattern type
    
    Args:
        event: {
            "query": "top 10 customers by revenue"
        }
    
    Returns:
        {
            "statusCode": 200,
            "body": {
                "pattern_type": "TOP_N",
                "confidence": 0.95,
                "keywords_matched": ["top", "by"],
                "suggested_template": "SELECT ... ORDER BY ... LIMIT ..."
            }
        }
    """
    try:
        query = event['query'].lower()
        
        # Pattern detection rules
        patterns = {
            "TOP_N": {
                "keywords": ["top", "best", "highest", "lowest", "rank"],
                "template": "SELECT {columns} FROM {table} ORDER BY {metric} DESC LIMIT {n}"
            },
            "AGGREGATION": {
                "keywords": ["total", "sum", "count", "average", "avg", "by"],
                "template": "SELECT {dimension}, {aggregation}({metric}) FROM {table} GROUP BY {dimension}"
            },
            "TREND": {
                "keywords": ["trend", "over time", "monthly", "yearly", "growth", "change"],
                "template": "SELECT {time_dimension}, {metric} FROM {table} GROUP BY {time_dimension} ORDER BY {time_dimension}"
            },
            "COMPARISON": {
                "keywords": ["compare", "comparison", "across", "between", "vs", "versus"],
                "template": "SELECT {dimensions}, {metric} FROM {table} GROUP BY {dimensions}"
            },
            "FILTER": {
                "keywords": ["where", "from", "in", "with", "find", "show"],
                "template": "SELECT {columns} FROM {table} WHERE {condition}"
            },
            "JOIN": {
                "keywords": ["with", "and", "including", "along with", "details"],
                "template": "SELECT {columns} FROM {table1} JOIN {table2} ON {condition}"
            }
        }
        
        # Score each pattern
        scores = {}
        for pattern_type, pattern_info in patterns.items():
            score = 0
            matched_keywords = []
            
            for keyword in pattern_info["keywords"]:
                if keyword in query:
                    score += 1
                    matched_keywords.append(keyword)
            
            if score > 0:
                scores[pattern_type] = {
                    "score": score,
                    "keywords": matched_keywords,
                    "template": pattern_info["template"]
                }
        
        # Determine best match
        if not scores:
            pattern_type = "FILTER"  # Default
            confidence = 0.5
            keywords_matched = []
            template = patterns["FILTER"]["template"]
        else:
            best_pattern = max(scores.items(), key=lambda x: x[1]["score"])
            pattern_type = best_pattern[0]
            keywords_matched = best_pattern[1]["keywords"]
            template = best_pattern[1]["template"]
            confidence = min(best_pattern[1]["score"] / 3.0, 1.0)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'pattern_type': pattern_type,
                'confidence': confidence,
                'keywords_matched': keywords_matched,
                'suggested_template': template
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Pattern classification failed'
            })
        }
