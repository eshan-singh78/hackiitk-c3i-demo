"""
File Hashing Utilities
Compute hashes for uploaded files
"""
import hashlib

def compute_file_hash(uploaded_file, algorithm: str = 'sha256') -> str:
    """
    Compute hash of uploaded file
    
    Args:
        uploaded_file: Streamlit uploaded file object
        algorithm: Hash algorithm to use
    
    Returns:
        Hex digest of file hash
    """
    
    # Read file content
    file_content = uploaded_file.read()
    
    # Reset file pointer for subsequent reads
    uploaded_file.seek(0)
    
    # Compute hash
    if algorithm == 'sha256':
        hasher = hashlib.sha256()
    elif algorithm == 'md5':
        hasher = hashlib.md5()
    else:
        raise ValueError(f"Unsupported hash algorithm: {algorithm}")
    
    hasher.update(file_content)
    
    return hasher.hexdigest()

def compute_text_hash(text: str, algorithm: str = 'sha256') -> str:
    """Compute hash of text string"""
    
    if algorithm == 'sha256':
        hasher = hashlib.sha256()
    elif algorithm == 'md5':
        hasher = hashlib.md5()
    else:
        raise ValueError(f"Unsupported hash algorithm: {algorithm}")
    
    hasher.update(text.encode('utf-8'))
    
    return hasher.hexdigest()
