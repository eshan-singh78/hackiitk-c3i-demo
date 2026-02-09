"""
LLM Inference Runner
Executes LLM inference with error handling
"""

def run_llm_inference(model, prompt: str) -> str:
    """
    Run LLM inference on a prompt
    
    Args:
        model: Loaded LLM model
        prompt: Input prompt text
    
    Returns:
        Generated response text
    """
    
    try:
        response = model(prompt)
        return response
    except Exception as e:
        return f"Error during inference: {str(e)}"

def run_batch_inference(model, prompts: list) -> list:
    """
    Run inference on multiple prompts
    
    Args:
        model: Loaded LLM model
        prompts: List of prompt strings
    
    Returns:
        List of response strings
    """
    
    responses = []
    for prompt in prompts:
        response = run_llm_inference(model, prompt)
        responses.append(response)
    
    return responses
