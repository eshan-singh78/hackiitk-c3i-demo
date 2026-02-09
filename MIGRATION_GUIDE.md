# Migration Guide: JSON to Document-Driven Checklists

## Overview

The checklist system has been refactored from JSON-based to **document-driven**. Instead of manually creating JSON files, you now upload or use checklist documents (PDF/DOCX/TXT) that are automatically parsed.

## What Changed

### Before (JSON-based)
```
checklists/
├── nist_csf.json
├── iso27001.json
└── custom.json
```

Users had to manually create JSON files with this structure:
```json
{
  "controls": [
    {
      "control_id": "PR.AC-1",
      "control_name": "Access Control",
      "requirement_text": "...",
      "keywords": ["access", "control", "auth"]
    }
  ]
}
```

### After (Document-driven)
```
checklist_docs/
├── nist_csf_template.pdf
├── iso27001_controls.docx
└── cis_benchmark.txt
```

Users upload or select checklist documents. The system:
1. Extracts text (with OCR support)
2. Detects control sections automatically
3. Generates keywords automatically
4. Caches parsed results

## New Features

### 1. Automatic Control Detection

The parser detects control IDs using patterns:
- **NIST CSF**: `ID.AM-1`, `PR.AC-2`, `DE.CM-3`
- **ISO 27001**: `A.9.1.1`, `A.12.3.1`
- **CIS Controls**: `Control 1.1`, `Control 5.3`
- **Generic**: `1.1`, `2.3.4`

### 2. Automatic Keyword Generation

Keywords are extracted from control text:
- Removes stopwords
- Extracts key phrases (e.g., "access control", "risk assessment")
- Ranks by frequency
- Returns top 8-10 keywords per control

### 3. Caching System

Parsed checklists are cached by file hash:
- First parse: ~5-10 seconds
- Subsequent uses: <1 second (cached)
- Cache location: `temp_runs/checklist_cache/`

### 4. Two Input Methods

**Option A: Upload Document**
- Click "Upload Checklist Document"
- Select PDF/DOCX/TXT file
- System parses and caches

**Option B: Use from Folder**
- Place documents in `checklist_docs/`
- Select from dropdown
- System parses on first use

## Migration Steps

### Step 1: Prepare Checklist Documents

If you have existing JSON checklists, you can:

**Option A: Convert to Text Format**
```python
# Convert JSON to readable text
import json

with open('checklists/nist_csf.json', 'r') as f:
    data = json.load(f)

with open('checklist_docs/nist_csf.txt', 'w') as f:
    for control in data['controls']:
        f.write(f"{control['control_id']}: {control['control_name']}\n")
        f.write(f"{control['requirement_text']}\n\n")
```

**Option B: Use Original Source Documents**
- Download official NIST CSF PDF
- Download ISO 27001 control document
- Use vendor-provided compliance templates

### Step 2: Place Documents

```bash
mkdir -p checklist_docs
cp your_checklist.pdf checklist_docs/
```

### Step 3: Use in Application

1. Start app: `streamlit run app.py`
2. In sidebar, select "Use from Folder"
3. Choose your checklist document
4. System parses automatically

## Document Format Requirements

### Recommended Format

```
CONTROL_ID: Control Name
Detailed requirement text describing what the policy must include.
Organizations shall implement specific controls and procedures.

CONTROL_ID: Next Control Name
Next requirement text...
```

### Example (NIST CSF)

```
ID.AM-1: Asset Management - Physical Devices
Policy must define processes for identifying and managing physical 
devices and systems. Include asset inventory procedures, device 
ownership assignment, and criticality classification.

ID.AM-2: Asset Management - Software Platforms
Policy must define processes for identifying and managing software 
platforms and applications. Include software inventory, licensing 
management, and version control.
```

### Supported Patterns

The parser recognizes these control ID formats:
- `ID.AM-1` (NIST CSF)
- `A.9.1.1` (ISO 27001)
- `Control 1.1` (CIS)
- `1.1` (Generic)

## Architecture Changes

### New Modules

1. **`data/checklist_doc_parser.py`**
   - Parses checklist documents
   - Detects control sections
   - Extracts control details

2. **`engine/keyword_builder.py`**
   - Auto-generates keywords
   - Extracts key phrases
   - Removes stopwords

3. **`utils/checklist_cache.py`**
   - Caches parsed checklists
   - Manages cache lifecycle
   - Retrieves by file hash

### Modified Modules

1. **`ui/sidebar_config.py`**
   - Added radio button for source selection
   - Added file uploader
   - Added folder dropdown

2. **`core/orchestrator.py`**
   - Calls parser instead of JSON loader
   - Handles caching
   - Saves parsed checklist to temp folder

3. **`app.py`**
   - Updated validation logic
   - Updated status messages

### Removed Dependencies

- `data/checklist_loader.py` (JSON loader) - **DEPRECATED**
- JSON checklist files - **NO LONGER REQUIRED**

## Testing

### Test the Parser

```bash
python test_checklist_parser.py
```

Expected output:
```
✓ Successfully parsed 15 controls
Control 1:
  ID: ID.AM-1
  Name: Asset Management - Physical Devices
  Keywords: asset, management, physical, devices, inventory
```

### Test in Application

1. Use sample: `checklist_docs/sample_nist_csf.txt`
2. Upload your policy document
3. Run analysis
4. Verify controls detected correctly

## Troubleshooting

### No Controls Detected

**Problem**: Parser returns 0 controls

**Solutions**:
- Verify control IDs follow supported patterns
- Check document formatting
- Enable OCR for scanned PDFs
- Review `temp_runs/*/parsed_checklist.json`

### Wrong Keywords Generated

**Problem**: Keywords don't match control content

**Solutions**:
- Keywords are auto-generated from text
- Edit `engine/keyword_builder.py` to customize
- Add domain-specific phrases to `common_phrases` list

### Slow Parsing

**Problem**: First parse takes too long

**Solutions**:
- Normal for large PDFs (5-10 seconds)
- Subsequent uses are cached (<1 second)
- Disable OCR if not needed
- Use text format instead of PDF

### Cache Issues

**Problem**: Changes to document not reflected

**Solutions**:
- Clear cache: `rm -rf temp_runs/checklist_cache/`
- Rename file to force re-parse
- Check file hash changed

## Best Practices

### 1. Document Preparation

- Use clear control ID patterns
- One control per section
- Include descriptive names
- Provide detailed requirements

### 2. Folder Organization

```
checklist_docs/
├── nist_csf_v1.1.txt          # Framework version
├── iso27001_2013.pdf          # Standard year
├── cis_controls_v8.docx       # Version number
└── custom_finance_2024.txt    # Domain + year
```

### 3. Naming Conventions

- Include framework name
- Include version/year
- Use underscores, not spaces
- Keep names descriptive

### 4. Maintenance

- Update documents when frameworks change
- Clear cache after major updates
- Test parsing after document changes
- Keep original source documents

## API Reference

### Parse Checklist Document

```python
from data.checklist_doc_parser import parse_checklist_document

controls = parse_checklist_document(
    file_path_or_obj="checklist_docs/nist_csf.txt",
    enable_ocr=True
)

# Returns list of control dictionaries:
# [
#   {
#     'control_id': 'ID.AM-1',
#     'control_name': 'Asset Management',
#     'requirement_text': '...',
#     'keywords': ['asset', 'management', ...]
#   }
# ]
```

### Generate Keywords

```python
from engine.keyword_builder import generate_keywords_from_control

keywords = generate_keywords_from_control(
    control_name="Access Control",
    requirement_text="Policy must define authentication..."
)

# Returns: ['access control', 'authentication', 'policy', ...]
```

### Cache Management

```python
from utils.checklist_cache import (
    get_cached_checklist,
    cache_checklist,
    clear_checklist_cache
)

# Check cache
cached = get_cached_checklist(uploaded_file)

# Save to cache
cache_checklist(uploaded_file, controls)

# Clear all cache
clear_checklist_cache()
```

## Backward Compatibility

### Using Old JSON Files

If you still have JSON files, you can:

1. **Convert to text** (recommended)
2. **Keep JSON loader** (add back `data/checklist_loader.py`)
3. **Hybrid approach** (support both)

### Conversion Script

```python
import json
from pathlib import Path

def convert_json_to_text(json_path, output_path):
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    with open(output_path, 'w') as f:
        for control in data['controls']:
            f.write(f"{control['control_id']}: {control['control_name']}\n")
            f.write(f"{control['requirement_text']}\n\n")

# Convert all JSON files
for json_file in Path('checklists').glob('*.json'):
    output = Path('checklist_docs') / f"{json_file.stem}.txt"
    convert_json_to_text(json_file, output)
```

## Support

For issues or questions:
1. Check parsed output: `temp_runs/*/parsed_checklist.json`
2. Test parser: `python test_checklist_parser.py`
3. Review logs in Streamlit console
4. Clear cache and retry
