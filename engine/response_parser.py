"""
LLM Response Parsing Module
Extracts structured data from LLM outputs
"""
import json
import re
from typing import Dict

def parse_llm_response(response: str) -> Dict:
    """
    Parse LLM response and extract JSON data
    
    Args:
        response: Raw LLM response text
    
    Returns:
        Parsed dictionary with coverage, missing_elements, suggested_policy_text
    """
    
    # Try to extract JSON from response
    json_match = re.search(r'\{.*\}', response, re.DOTALL)
    
    if json_match:
        try:
            parsed = json.loads(json_match.group())
            
            # Validate required fields
            result = {
                'coverage': parsed.get('coverage', 'NO').upper(),
                'missing_elements': parsed.get('missing_elements', []),
                'suggested_policy_text': parsed.get('suggested_policy_text', '')
            }
            
            # Normalize coverage value
            if result['coverage'] not in ['YES', 'PARTIAL', 'NO']:
                result['coverage'] = 'NO'
            
            return result
            
        except json.JSONDecodeError:
            pass
    
    # Fallback: try to parse without JSON
    return parse_fallback(response)

def parse_fallback(response: str) -> Dict:
    """
    Fallback parser when JSON extraction fails
    
    Args:
        response: Raw response text
    
    Returns:
        Best-effort parsed dictionary
    """
    
    response_lower = response.lower()
    
    # Determine coverage
    if 'yes' in response_lower and 'no' not in response_lower:
        coverage = 'YES'
    elif 'partial' in response_lower:
        coverage = 'PARTIAL'
    else:
        coverage = 'NO'
    
    return {
        'coverage': coverage,
        'missing_elements': ['Unable to parse detailed elements'],
        'suggested_policy_text': 'Review policy manually for this control'
    }
