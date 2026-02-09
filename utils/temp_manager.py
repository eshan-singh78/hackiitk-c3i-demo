"""
Temporary Folder Management Module
Creates and manages per-assessment temp folders
"""
import shutil
from pathlib import Path
from datetime import datetime

TEMP_BASE_DIR = Path("temp_runs")

def create_temp_folder(file_hash: str) -> Path:
    """
    Create a temporary folder for this analysis run
    
    Args:
        file_hash: Hash of the uploaded file
    
    Returns:
        Path to created temp folder
    """
    
    # Create base temp directory if it doesn't exist
    TEMP_BASE_DIR.mkdir(exist_ok=True)
    
    # Create timestamped folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"{timestamp}_{file_hash[:8]}"
    temp_folder = TEMP_BASE_DIR / folder_name
    
    temp_folder.mkdir(exist_ok=True)
    
    return temp_folder

def cleanup_old_runs(max_runs: int = 10):
    """
    Delete old temp run folders, keeping only the most recent N
    
    Args:
        max_runs: Maximum number of runs to keep
    """
    
    if not TEMP_BASE_DIR.exists():
        return
    
    # Get all run folders sorted by creation time
    run_folders = sorted(
        [f for f in TEMP_BASE_DIR.iterdir() if f.is_dir()],
        key=lambda x: x.stat().st_ctime,
        reverse=True
    )
    
    # Delete old folders
    for folder in run_folders[max_runs:]:
        try:
            shutil.rmtree(folder)
        except Exception:
            pass  # Ignore errors during cleanup

def list_temp_runs() -> list:
    """List all temp run folders"""
    
    if not TEMP_BASE_DIR.exists():
        return []
    
    return sorted(
        [f.name for f in TEMP_BASE_DIR.iterdir() if f.is_dir()],
        reverse=True
    )

def delete_temp_run(folder_name: str):
    """Delete a specific temp run folder"""
    
    folder_path = TEMP_BASE_DIR / folder_name
    
    if folder_path.exists():
        shutil.rmtree(folder_path)
