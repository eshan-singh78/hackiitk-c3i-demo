"""
Checklist Parsing Cache
Caches parsed checklists by file hash to avoid re-parsing
"""
import json
from pathlib import Path
from typing import List, Dict, Optional

from utils.file_hash import compute_file_hash

CACHE_DIR = Path("temp_runs") / "checklist_cache"

def get_cached_checklist(uploaded_file) -> Optional[List[Dict]]:
    """
    Retrieve cached parsed checklist if available
    
    Args:
        uploaded_file: Uploaded file object
    
    Returns:
        List of controls or None if not cached
    """
    
    # Compute file hash
    file_hash = compute_file_hash(uploaded_file)
    
    # Check cache
    cache_file = CACHE_DIR / f"{file_hash}.json"
    
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get('controls', [])
        except Exception:
            return None
    
    return None

def cache_checklist(uploaded_file, controls: List[Dict]):
    """
    Cache parsed checklist
    
    Args:
        uploaded_file: Uploaded file object
        controls: List of parsed controls
    """
    
    # Create cache directory
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Compute file hash
    file_hash = compute_file_hash(uploaded_file)
    
    # Save to cache
    cache_file = CACHE_DIR / f"{file_hash}.json"
    
    cache_data = {
        'file_name': uploaded_file.name,
        'file_hash': file_hash,
        'num_controls': len(controls),
        'controls': controls
    }
    
    with open(cache_file, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, indent=2, ensure_ascii=False)

def clear_checklist_cache():
    """Clear all cached checklists"""
    
    if CACHE_DIR.exists():
        for cache_file in CACHE_DIR.glob("*.json"):
            cache_file.unlink()
