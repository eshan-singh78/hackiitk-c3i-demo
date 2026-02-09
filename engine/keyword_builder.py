"""
Keyword Generation Module
Auto-generates keywords from control text
"""
import re
from typing import List, Set
from collections import Counter

# Common stopwords to exclude
STOPWORDS = {
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has', 'he',
    'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the', 'to', 'was', 'will', 'with',
    'this', 'these', 'those', 'such', 'must', 'shall', 'should', 'can', 'may',
    'all', 'any', 'each', 'every', 'some', 'other', 'than', 'then', 'there',
    'when', 'where', 'which', 'who', 'why', 'how', 'or', 'not', 'but', 'if'
}

def extract_keywords(text: str, max_keywords: int = 8) -> List[str]:
    """
    Extract keywords from control text
    
    Args:
        text: Control requirement text
        max_keywords: Maximum number of keywords to return
    
    Returns:
        List of keywords (lowercase, deduplicated)
    """
    
    if not text:
        return []
    
    # Convert to lowercase
    text_lower = text.lower()
    
    # Extract words (alphanumeric sequences)
    words = re.findall(r'\b[a-z]{3,}\b', text_lower)
    
    # Remove stopwords
    filtered_words = [w for w in words if w not in STOPWORDS]
    
    # Count frequency
    word_counts = Counter(filtered_words)
    
    # Get most common words
    top_words = [word for word, count in word_counts.most_common(max_keywords)]
    
    # Deduplicate while preserving order
    keywords = []
    seen = set()
    for word in top_words:
        if word not in seen:
            keywords.append(word)
            seen.add(word)
    
    return keywords

def extract_key_phrases(text: str, max_phrases: int = 5) -> List[str]:
    """
    Extract multi-word key phrases
    
    Args:
        text: Control requirement text
        max_phrases: Maximum number of phrases to return
    
    Returns:
        List of key phrases
    """
    
    if not text:
        return []
    
    text_lower = text.lower()
    
    # Common security-related phrases
    common_phrases = [
        'access control', 'risk assessment', 'incident response',
        'patch management', 'vulnerability scanning', 'data protection',
        'encryption', 'authentication', 'authorization', 'backup',
        'disaster recovery', 'business continuity', 'security monitoring',
        'audit logging', 'least privilege', 'multi-factor', 'mfa',
        'identity management', 'asset management', 'threat detection',
        'security awareness', 'vendor management', 'third-party'
    ]
    
    found_phrases = []
    for phrase in common_phrases:
        if phrase in text_lower:
            found_phrases.append(phrase)
    
    return found_phrases[:max_phrases]

def generate_keywords_from_control(control_name: str, requirement_text: str) -> List[str]:
    """
    Generate comprehensive keyword list from control
    
    Args:
        control_name: Name of the control
        requirement_text: Requirement description
    
    Returns:
        Combined list of keywords
    """
    
    # Extract from both name and text
    name_keywords = extract_keywords(control_name, max_keywords=3)
    text_keywords = extract_keywords(requirement_text, max_keywords=8)
    phrases = extract_key_phrases(requirement_text, max_phrases=3)
    
    # Combine and deduplicate
    all_keywords = []
    seen = set()
    
    # Add phrases first (higher priority)
    for phrase in phrases:
        if phrase not in seen:
            all_keywords.append(phrase)
            seen.add(phrase)
    
    # Add name keywords
    for kw in name_keywords:
        if kw not in seen:
            all_keywords.append(kw)
            seen.add(kw)
    
    # Add text keywords
    for kw in text_keywords:
        if kw not in seen:
            all_keywords.append(kw)
            seen.add(kw)
    
    return all_keywords[:10]  # Limit to top 10
