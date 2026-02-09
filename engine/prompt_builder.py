"""
LLM Prompt Construction Module
Builds structured prompts for policy analysis
"""

def build_analysis_prompt(control_name: str, requirement_text: str, policy_text: str) -> str:
    """
    Build a structured prompt for LLM analysis
    
    Args:
        control_name: Name of the control being analyzed
        requirement_text: Description of control requirements
        policy_text: Excerpt from policy document
    
    Returns:
        Formatted prompt string
    """
    
    prompt = f"""You are a cybersecurity policy auditor analyzing organizational policies.

Control Name: {control_name}

Control Requirement:
{requirement_text}

Organization Policy Text:
{policy_text}

Task: Determine if the policy text adequately covers the control requirement.

Respond ONLY with valid JSON in this exact format:
{{
  "coverage": "YES or PARTIAL or NO",
  "missing_elements": ["list", "of", "missing", "elements"],
  "suggested_policy_text": "suggested policy text to add"
}}

Rules:
- coverage: "YES" if fully covered, "PARTIAL" if partially covered, "NO" if not covered
- missing_elements: list specific missing requirements (empty list if coverage is YES)
- suggested_policy_text: concrete policy text to add (empty string if coverage is YES)

JSON Response:"""
    
    return prompt

def build_custom_prompt(template: str, variables: dict) -> str:
    """
    Build prompt from custom template with variable substitution
    
    Args:
        template: Prompt template with {variable} placeholders
        variables: Dictionary of variable values
    
    Returns:
        Formatted prompt
    """
    
    try:
        return template.format(**variables)
    except KeyError as e:
        raise ValueError(f"Missing variable in template: {e}")
