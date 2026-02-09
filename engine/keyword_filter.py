"""
Keyword Pre-filtering Module
Fast filtering before expensive LLM calls
"""
from typing import List

def keyword_precheck(text: str, keywords: List[str]) -> bool:
    """
    Check if text contains any of the specified keywords
    
    Args:
        text: Text to search
        keywords: List of keywords to look for
    
    Returns:
        True if any keyword found, False otherwise
    """
    
    if not keywords:
        return True  # No keywords specified, analyze all chunks
    
    text_lower = text.lower()
    
    for keyword in keywords:
        if keyword.lower() in text_lower:
            return True
    
    return False

def extract_keyword_context(text: str, keyword: str, context_chars: int = 100) -> List[str]:
    """
    Extract text snippets around keyword occurrences
    
    Args:
        text: Full text
        keyword: Keyword to find
        context_chars: Characters to include before/after keyword
    
    Returns:
        List of context snippets
    """
    
    text_lower = text.lower()
    keyword_lower = keyword.lower()
    
    contexts = []
    start = 0
    
    while True:
        pos = text_lower.find(keyword_lower, start)
        if pos == -1:
            break
        
        context_start = max(0, pos - context_chars)
        context_end = min(len(text), pos + len(keyword) + context_chars)
        
        context = text[context_start:context_end]
        contexts.append(context)
        
        start = pos + 1
    
    return contexts
