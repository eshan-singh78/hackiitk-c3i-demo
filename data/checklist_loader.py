"""
Checklist Loading Module
Loads compliance framework checklists from JSON files
"""
import json
from pathlib import Path
from typing import List, Dict

def load_checklist(checklist_path: str) -> List[Dict]:
    """
    Load checklist from JSON file
    
    Args:
        checklist_path: Path to checklist JSON file
    
    Returns:
        List of control dictionaries
    """
    
    path = Path(checklist_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Checklist not found: {checklist_path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Validate checklist structure
    if isinstance(data, dict) and 'controls' in data:
        controls = data['controls']
    elif isinstance(data, list):
        controls = data
    else:
        raise ValueError("Invalid checklist format")
    
    # Validate each control
    for control in controls:
        if 'control_id' not in control:
            raise ValueError("Control missing 'control_id' field")
        if 'control_name' not in control:
            raise ValueError("Control missing 'control_name' field")
        if 'requirement_text' not in control:
            raise ValueError("Control missing 'requirement_text' field")
    
    return controls

def list_available_checklists(checklists_dir: str = "checklists") -> List[str]:
    """
    List all available checklist files
    
    Args:
        checklists_dir: Directory containing checklists
    
    Returns:
        List of checklist filenames
    """
    
    path = Path(checklists_dir)
    
    if not path.exists():
        return []
    
    return [f.name for f in path.glob("*.json")]
