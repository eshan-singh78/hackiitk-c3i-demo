"""
Test script for document-driven checklist parser
"""
from pathlib import Path
from data.checklist_doc_parser import parse_checklist_document
import json

def test_parser():
    """Test the checklist document parser"""
    
    print("=" * 60)
    print("CHECKLIST DOCUMENT PARSER TEST")
    print("=" * 60)
    
    # Test with sample NIST document
    sample_file = Path("checklist_docs/sample_nist_csf.txt")
    
    if not sample_file.exists():
        print(f"✗ Sample file not found: {sample_file}")
        return
    
    print(f"\n📄 Parsing: {sample_file.name}")
    print("-" * 60)
    
    try:
        controls = parse_checklist_document(str(sample_file), enable_ocr=False)
        
        print(f"\n✓ Successfully parsed {len(controls)} controls\n")
        
        # Display first 3 controls
        for i, control in enumerate(controls[:3], 1):
            print(f"Control {i}:")
            print(f"  ID: {control['control_id']}")
            print(f"  Name: {control['control_name']}")
            print(f"  Keywords: {', '.join(control['keywords'][:5])}")
            print(f"  Requirement (first 100 chars): {control['requirement_text'][:100]}...")
            print()
        
        if len(controls) > 3:
            print(f"... and {len(controls) - 3} more controls")
        
        # Save to JSON for inspection
        output_file = Path("temp_runs/test_parsed_checklist.json")
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({'controls': controls}, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Full output saved to: {output_file}")
        
        print("\n" + "=" * 60)
        print("TEST PASSED")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_parser()
