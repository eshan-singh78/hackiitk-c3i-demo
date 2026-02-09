"""
Application Orchestrator
Coordinates the entire analysis workflow
"""
import streamlit as st
from pathlib import Path
import json

from data.extractors import extract_text_from_file
from data.checklist_doc_parser import parse_checklist_document
from core.chunker import chunk_text_with_overlap
from utils.checklist_cache import get_cached_checklist, cache_checklist
from engine.analyzer import analyze_all_controls
from llm.model_loader import load_llm_model
from utils.temp_manager import create_temp_folder
from utils.file_hash import compute_file_hash

def run_analysis(uploaded_file, config: dict) -> dict:
    """
    Main orchestration function for policy gap analysis
    
    Args:
        uploaded_file: Streamlit uploaded file object
        config: Configuration dictionary from sidebar
    
    Returns:
        Dictionary containing all analysis results
    """
    
    # Create temp folder for this run
    file_hash = compute_file_hash(uploaded_file)
    temp_folder = create_temp_folder(file_hash)
    
    st.info(f"📁 Working directory: `{temp_folder}`")
    
    # Step 1: Load LLM Model
    with st.spinner("🤖 Loading LLM model..."):
        model = load_llm_model(config['model_path'])
        st.success("✓ Model loaded")
    
    # Step 2: Parse Checklist Document
    with st.spinner("📋 Parsing compliance checklist..."):
        # Determine checklist source
        if config['checklist_file']:
            # Uploaded file
            checklist_file = config['checklist_file']
            
            # Check cache first
            cached_checklist = get_cached_checklist(checklist_file)
            
            if cached_checklist:
                checklist = cached_checklist
                st.info("✓ Using cached checklist")
            else:
                # Parse document
                checklist = parse_checklist_document(
                    checklist_file,
                    enable_ocr=config['enable_ocr']
                )
                
                # Cache for future use
                cache_checklist(checklist_file, checklist)
                st.info("✓ Checklist parsed and cached")
        
        elif config['checklist_path']:
            # File from folder
            checklist = parse_checklist_document(
                config['checklist_path'],
                enable_ocr=config['enable_ocr']
            )
        else:
            st.error("No checklist provided")
            return None
        
        # Save parsed checklist to temp folder
        checklist_file_path = Path(temp_folder) / "parsed_checklist.json"
        import json
        checklist_file_path.write_text(
            json.dumps({'controls': checklist}, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
        
        st.success(f"✓ Parsed {len(checklist)} controls")
    
    # Step 3: Extract Text
    with st.spinner("📄 Extracting text from document..."):
        extracted_text = extract_text_from_file(
            uploaded_file,
            enable_ocr=config['enable_ocr'],
            ocr_threshold=config['ocr_threshold']
        )
        
        # Save extracted text
        text_file = Path(temp_folder) / "extracted_text.txt"
        text_file.write_text(extracted_text, encoding='utf-8')
        
        st.success(f"✓ Extracted {len(extracted_text)} characters")
    
    # Step 4: Chunk Text
    with st.spinner("✂️ Chunking document..."):
        chunks = chunk_text_with_overlap(
            extracted_text,
            chunk_size=config['chunk_size'],
            overlap=config['chunk_overlap']
        )
        
        # Save chunks
        chunks_file = Path(temp_folder) / "chunks.json"
        chunks_file.write_text(
            json.dumps(chunks, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
        
        st.success(f"✓ Created {len(chunks)} chunks")
    
    # Step 5: Analyze Controls
    with st.spinner("🔍 Analyzing policy against controls..."):
        analysis_results = analyze_all_controls(
            model=model,
            checklist=checklist,
            chunks=chunks,
            temp_folder=temp_folder
        )
        
        st.success("✓ Analysis complete")
    
    # Compile final results
    results = {
        'temp_folder': temp_folder,
        'file_name': uploaded_file.name,
        'file_hash': file_hash,
        'extracted_text_length': len(extracted_text),
        'num_chunks': len(chunks),
        'checklist_name': config['checklist_file'].name if config['checklist_file'] else Path(config['checklist_path']).stem if config['checklist_path'] else 'Unknown',
        'num_controls': len(checklist),
        'analysis_results': analysis_results,
        'config': config
    }
    
    # Save final results
    results_file = Path(temp_folder) / "final_report.json"
    results_file.write_text(
        json.dumps(results, indent=2, ensure_ascii=False, default=str),
        encoding='utf-8'
    )
    
    return results
