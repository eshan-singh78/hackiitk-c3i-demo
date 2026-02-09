"""
Document Text Extraction Module
Handles extraction from various file formats with OCR support
"""
import io
from pathlib import Path
from typing import Union

def extract_text_from_file(uploaded_file, enable_ocr: bool = True, ocr_threshold: int = 50) -> str:
    """
    Extract text from uploaded file with OCR fallback
    
    Args:
        uploaded_file: Streamlit uploaded file object
        enable_ocr: Whether to use OCR fallback
        ocr_threshold: Minimum characters before triggering OCR
    
    Returns:
        Extracted text
    """
    
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    if file_type == 'txt':
        return extract_text_txt(uploaded_file)
    elif file_type == 'pdf':
        return extract_text_pdf(uploaded_file, enable_ocr, ocr_threshold)
    elif file_type == 'docx':
        return extract_text_docx(uploaded_file)
    elif file_type in ['png', 'jpg', 'jpeg']:
        if enable_ocr:
            return extract_text_from_image(uploaded_file)
        else:
            raise ValueError("OCR is disabled. Cannot extract text from images.")
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

def extract_text_txt(uploaded_file) -> str:
    """Extract text from TXT file"""
    return uploaded_file.read().decode('utf-8', errors='ignore')

def extract_text_pdf(uploaded_file, enable_ocr: bool, ocr_threshold: int) -> str:
    """Extract text from PDF with OCR fallback"""
    import pdfplumber
    
    # Try standard extraction first
    text = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    
    # Check if OCR is needed
    if enable_ocr and len(text.strip()) < ocr_threshold:
        # Fallback to OCR
        uploaded_file.seek(0)  # Reset file pointer
        ocr_text = extract_text_with_ocr(uploaded_file)
        if len(ocr_text) > len(text):
            text = ocr_text
    
    return text

def extract_text_docx(uploaded_file) -> str:
    """Extract text from DOCX file"""
    from docx import Document
    
    doc = Document(uploaded_file)
    text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    
    return text

def extract_text_with_ocr(uploaded_file) -> str:
    """
    Extract text using OCR from PDF or image
    
    Args:
        uploaded_file: File object
    
    Returns:
        OCR-extracted text
    """
    import pytesseract
    from pdf2image import convert_from_bytes
    from PIL import Image
    
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    if file_type == 'pdf':
        # Convert PDF to images
        images = convert_from_bytes(uploaded_file.read())
        
        text = ""
        for img in images:
            page_text = pytesseract.image_to_string(img)
            text += page_text + "\n"
        
        return text
    else:
        # Direct image OCR
        return extract_text_from_image(uploaded_file)

def extract_text_from_image(uploaded_file) -> str:
    """Extract text from image using OCR"""
    import pytesseract
    from PIL import Image
    
    image = Image.open(uploaded_file)
    text = pytesseract.image_to_string(image)
    
    return text
