"""
Result Aggregation Module
Combines analysis results across multiple chunks
"""
from typing import List, Dict

def aggregate_control_results(chunk_results: List[Dict]) -> Dict:
    """
    Aggregate analysis results from multiple chunks for a single control
    
    Args:
        chunk_results: List of analysis results from different chunks
    
    Returns:
        Aggregated result dictionary
    """
    
    if not chunk_results:
        return {
            'coverage': 'NO',
            'missing_elements': [],
            'suggested_policy_text': '',
            'analyzed_chunks': 0
        }
    
    # Determine overall coverage
    coverages = [r.get('coverage', 'NO') for r in chunk_results]
    
    if 'YES' in coverages:
        overall_coverage = 'YES'
    elif 'PARTIAL' in coverages:
        overall_coverage = 'PARTIAL'
    else:
        overall_coverage = 'NO'
    
    # Collect all missing elements (deduplicated)
    all_missing = []
    for result in chunk_results:
        missing = result.get('missing_elements', [])
        if isinstance(missing, list):
            all_missing.extend(missing)
    
    unique_missing = list(set(all_missing))
    
    # Select best suggestion (prefer longer, more detailed ones)
    suggestions = [
        r.get('suggested_policy_text', '')
        for r in chunk_results
        if r.get('suggested_policy_text')
    ]
    
    best_suggestion = ''
    if suggestions:
        # Pick the longest suggestion as it's likely most comprehensive
        best_suggestion = max(suggestions, key=len)
    
    # Collect chunk IDs that were analyzed
    analyzed_chunks = [r.get('chunk_id') for r in chunk_results if 'chunk_id' in r]
    
    return {
        'coverage': overall_coverage,
        'missing_elements': unique_missing,
        'suggested_policy_text': best_suggestion,
        'analyzed_chunks': len(analyzed_chunks),
        'chunk_ids': analyzed_chunks,
        'raw_chunk_results': chunk_results
    }
