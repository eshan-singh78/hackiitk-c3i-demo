"""
Text Chunking Module
Splits documents into overlapping chunks for analysis
"""
from typing import List, Dict

def chunk_text_with_overlap(text: str, chunk_size: int = 1500, overlap: int = 200) -> List[Dict]:
    """
    Split text into overlapping chunks
    
    Args:
        text: Input text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Number of overlapping characters between chunks
    
    Returns:
        List of chunk dictionaries with id, text, start, end
    """
    
    if not text:
        return []
    
    chunks = []
    start = 0
    chunk_id = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        
        chunk_text = text[start:end]
        
        chunks.append({
            'chunk_id': chunk_id,
            'text': chunk_text,
            'start_pos': start,
            'end_pos': end,
            'length': len(chunk_text)
        })
        
        chunk_id += 1
        
        # Move start position forward, accounting for overlap
        if end >= len(text):
            break
        
        start = end - overlap
    
    return chunks

def get_chunk_by_id(chunks: List[Dict], chunk_id: int) -> Dict:
    """Retrieve a specific chunk by ID"""
    for chunk in chunks:
        if chunk['chunk_id'] == chunk_id:
            return chunk
    return None
