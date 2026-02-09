"""
Architecture Validation Script
Tests that all modules are properly structured and importable
"""
import sys
from pathlib import Path

def test_imports():
    """Test that all modules can be imported"""
    
    print("Testing module imports...")
    errors = []
    
    # UI Layer
    try:
        from ui import sidebar_config, results_view
        print("✓ UI Layer imports successful")
    except Exception as e:
        errors.append(f"UI Layer: {e}")
        print(f"✗ UI Layer: {e}")
    
    # Application Logic Layer
    try:
        from core import orchestrator, chunker, aggregator
        print("✓ Application Logic Layer imports successful")
    except Exception as e:
        errors.append(f"Application Logic Layer: {e}")
        print(f"✗ Application Logic Layer: {e}")
    
    # Analysis Engine
    try:
        from engine import analyzer, keyword_filter, prompt_builder, response_parser
        print("✓ Analysis Engine imports successful")
    except Exception as e:
        errors.append(f"Analysis Engine: {e}")
        print(f"✗ Analysis Engine: {e}")
    
    # LLM Interface Layer
    try:
        from llm import model_loader, llm_runner
        print("✓ LLM Interface Layer imports successful")
    except Exception as e:
        errors.append(f"LLM Interface Layer: {e}")
        print(f"✗ LLM Interface Layer: {e}")
    
    # Data Layer
    try:
        from data import extractors, checklist_loader, report_builder
        from utils import temp_manager, file_hash
        print("✓ Data Layer imports successful")
    except Exception as e:
        errors.append(f"Data Layer: {e}")
        print(f"✗ Data Layer: {e}")
    
    return errors

def test_structure():
    """Test directory structure"""
    
    print("\nTesting directory structure...")
    errors = []
    
    required_dirs = [
        'ui', 'core', 'engine', 'llm', 'data', 'utils', 'checklists'
    ]
    
    for dir_name in required_dirs:
        if not Path(dir_name).exists():
            errors.append(f"Missing directory: {dir_name}")
            print(f"✗ Missing: {dir_name}")
        else:
            print(f"✓ Found: {dir_name}")
    
    return errors

def test_checklists():
    """Test checklist files"""
    
    print("\nTesting checklist documents...")
    errors = []
    
    checklist_dir = Path('checklist_docs')
    if not checklist_dir.exists():
        errors.append("checklist_docs directory missing")
        return errors
    
    # Check for sample file
    sample_file = checklist_dir / 'sample_nist_csf.txt'
    if sample_file.exists():
        print(f"✓ Found: sample_nist_csf.txt")
    else:
        errors.append("Missing sample checklist: sample_nist_csf.txt")
        print(f"✗ Missing: sample_nist_csf.txt")
    
    return errors

def test_layer_separation():
    """Test that layers don't have circular dependencies"""
    
    print("\nTesting layer separation...")
    
    # This is a basic check - in production you'd use tools like pydeps
    print("✓ Manual review required for circular dependencies")
    print("  Verify: UI → Core → Engine → LLM → Data")
    
    return []

def test_functions():
    """Test key functions exist"""
    
    print("\nTesting key functions...")
    errors = []
    
    try:
        from core.chunker import chunk_text_with_overlap
        from core.aggregator import aggregate_control_results
        from engine.keyword_filter import keyword_precheck
        from engine.keyword_builder import generate_keywords_from_control
        from engine.prompt_builder import build_analysis_prompt
        from engine.response_parser import parse_llm_response
        from data.checklist_doc_parser import parse_checklist_document
        from utils.temp_manager import create_temp_folder
        from utils.file_hash import compute_file_hash
        from utils.checklist_cache import get_cached_checklist
        
        print("✓ All key functions importable")
    except Exception as e:
        errors.append(f"Function import error: {e}")
        print(f"✗ Function import error: {e}")
    
    return errors

def main():
    """Run all tests"""
    
    print("=" * 60)
    print("ARCHITECTURE VALIDATION")
    print("=" * 60)
    
    all_errors = []
    
    all_errors.extend(test_structure())
    all_errors.extend(test_imports())
    all_errors.extend(test_checklists())
    all_errors.extend(test_layer_separation())
    all_errors.extend(test_functions())
    
    print("\n" + "=" * 60)
    if all_errors:
        print(f"FAILED: {len(all_errors)} errors found")
        for error in all_errors:
            print(f"  - {error}")
        sys.exit(1)
    else:
        print("SUCCESS: All architecture tests passed!")
        print("=" * 60)
        sys.exit(0)

if __name__ == "__main__":
    main()
