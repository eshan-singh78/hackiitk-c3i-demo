"""
Document-Driven Checklist Parser
Extracts controls from checklist documents (PDF/DOCX/TXT)
"""
import re
from typing import List, Dict, Optional
from pathlib import Path
import json

from data.extractors import extract_text_from_file
from engine.keyword_builder import generate_keywords_from_control

# Control ID patterns for various frameworks
CONTROL_PATTERNS = [
    # NIST CSF: ID.AM-1, PR.AC-2, DE.CM-3, RS.RP-1, RC.CO-2
    r'\b([A-Z]{2}\.[A-Z]{2}-\d+)\b',
    
    # ISO 27001: A.9.1.1, A.12.3.1
    r'\b(A\.\d+\.\d+(?:\.\d+)?)\b',
    
    # CIS Controls: Control 1.1, Control 5.3
    r'\bControl\s+(\d+\.\d+)\b',
    
    # Generic numbered: 1.1, 2.3.4
    r'\b(\d+\.\d+(?:\.\d+)?)\b',
]

def parse_checklist_document(file_path_or_obj, enable_ocr: bool = True) -> List[Dict]:
    """
    Parse checklist document and extract controls
    
    Args:
        file_path_or_obj: File path string or uploaded file object
        enable_ocr: Enable OCR for scanned documents
    
    Returns:
        List of control dictionaries
    """
    
    # Extract text
    if isinstance(file_path_or_obj, (str, Path)):
        # File path - read from disk
        with open(file_path_or_obj, 'rb') as f:
            # Create a mock uploaded file object
            class MockFile:
                def __init__(self, path):
                    self.name = Path(path).name
                    self._content = open(path, 'rb').read()
                    self._pos = 0
                
                def read(self, size=-1):
                    if size == -1:
                        result = self._content[self._pos:]
                        self._pos = len(self._content)
                    else:
                        result = self._content[self._pos:self._pos + size]
                        self._pos += size
                    return result
                
                def seek(self, pos):
                    self._pos = pos
            
            file_obj = MockFile(file_path_or_obj)
            text = extract_text_from_file(file_obj, enable_ocr=enable_ocr, ocr_threshold=50)
    else:
        # Uploaded file object
        text = extract_text_from_file(file_path_or_obj, enable_ocr=enable_ocr, ocr_threshold=50)
    
    # Detect and parse controls
    controls = detect_controls(text)
    
    return controls

def detect_controls(text: str) -> List[Dict]:
    """
    Detect control sections in text using pattern matching
    
    Args:
        text: Extracted text from checklist document
    
    Returns:
        List of parsed controls
    """
    
    controls = []
    
    # Try each pattern
    for pattern in CONTROL_PATTERNS:
        matches = list(re.finditer(pattern, text))
        
        if len(matches) >= 3:  # Need at least 3 matches to be confident
            controls = parse_with_pattern(text, pattern, matches)
            if controls:
                break
    
    # Fallback: section-based parsing
    if not controls:
        controls = parse_by_sections(text)
    
    return controls

def parse_with_pattern(text: str, pattern: str, matches: List) -> List[Dict]:
    """
    Parse controls using detected pattern
    
    Args:
        text: Full text
        pattern: Regex pattern that matched
        matches: List of regex match objects
    
    Returns:
        List of control dictionaries
    """
    
    controls = []
    
    for i, match in enumerate(matches):
        control_id = match.group(1)
        start_pos = match.start()
        
        # Find end position (start of next control or end of text)
        if i + 1 < len(matches):
            end_pos = matches[i + 1].start()
        else:
            end_pos = len(text)
        
        # Extract control section
        section_text = text[start_pos:end_pos].strip()
        
        # Parse control details
        control = parse_control_section(control_id, section_text)
        
        if control:
            controls.append(control)
    
    return controls

def parse_control_section(control_id: str, section_text: str) -> Optional[Dict]:
    """
    Parse individual control section
    
    Args:
        control_id: Control identifier
        section_text: Text of control section
    
    Returns:
        Control dictionary or None
    """
    
    lines = section_text.split('\n')
    
    # First line often contains control name
    control_name = extract_control_name(lines)
    
    # Remaining text is requirement
    requirement_text = extract_requirement_text(section_text, control_id)
    
    # Skip if too short
    if len(requirement_text) < 20:
        return None
    
    # Generate keywords
    keywords = generate_keywords_from_control(control_name, requirement_text)
    
    return {
        'control_id': control_id,
        'control_name': control_name,
        'requirement_text': requirement_text,
        'keywords': keywords
    }

def extract_control_name(lines: List[str]) -> str:
    """Extract control name from section lines"""
    
    # Look for first substantial line after control ID
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        
        # Skip lines that are just the control ID
        if re.match(r'^[A-Z]{2}\.[A-Z]{2}-\d+$', line):
            continue
        if re.match(r'^A\.\d+\.\d+', line):
            continue
        if re.match(r'^Control\s+\d+', line):
            continue
        
        # Skip very short lines
        if len(line) < 5:
            continue
        
        # This is likely the control name
        # Clean up common prefixes
        line = re.sub(r'^Control\s+\d+[\.:]\s*', '', line)
        line = re.sub(r'^[A-Z]{2}\.[A-Z]{2}-\d+[\.:]\s*', '', line)
        line = re.sub(r'^A\.\d+\.\d+[\.:]\s*', '', line)
        
        return line[:100]  # Limit length
    
    return "Unnamed Control"

def extract_requirement_text(section_text: str, control_id: str) -> str:
    """Extract requirement text from section"""
    
    # Remove control ID from text
    text = re.sub(r'\b' + re.escape(control_id) + r'\b', '', section_text)
    
    # Clean up
    text = text.strip()
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text

def parse_by_sections(text: str) -> List[Dict]:
    """
    Fallback parser using section headers
    
    Args:
        text: Full text
    
    Returns:
        List of controls
    """
    
    controls = []
    
    # Split by common section markers
    sections = re.split(r'\n\s*\n', text)
    
    control_counter = 1
    
    for section in sections:
        section = section.strip()
        
        # Skip short sections
        if len(section) < 50:
            continue
        
        # Skip table of contents, headers, etc.
        if any(skip in section.lower() for skip in ['table of contents', 'introduction', 'overview']):
            continue
        
        lines = section.split('\n')
        if len(lines) < 2:
            continue
        
        # First line is likely the name
        control_name = lines[0].strip()[:100]
        requirement_text = ' '.join(lines[1:]).strip()
        
        if len(requirement_text) < 20:
            continue
        
        keywords = generate_keywords_from_control(control_name, requirement_text)
        
        controls.append({
            'control_id': f'CTRL-{control_counter:03d}',
            'control_name': control_name,
            'requirement_text': requirement_text,
            'keywords': keywords
        })
        
        control_counter += 1
    
    return controls

def save_parsed_checklist(controls: List[Dict], output_path: str):
    """Save parsed checklist to JSON file"""
    
    output_data = {
        'framework': 'Parsed from Document',
        'num_controls': len(controls),
        'controls': controls
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dumps(output_data, f, indent=2, ensure_ascii=False)

def load_parsed_checklist(checklist_path: str) -> List[Dict]:
    """Load previously parsed checklist from JSON"""
    
    with open(checklist_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data.get('controls', [])
