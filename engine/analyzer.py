"""
Main Analysis Engine
Orchestrates control analysis across chunks
"""
import streamlit as st
from typing import List, Dict
from pathlib import Path
import json

from engine.keyword_filter import keyword_precheck
from engine.prompt_builder import build_analysis_prompt
from engine.response_parser import parse_llm_response
from core.aggregator import aggregate_control_results
from llm.llm_runner import run_llm_inference

def analyze_all_controls(model, checklist: List[Dict], chunks: List[Dict], temp_folder: str) -> Dict:
    """
    Analyze all controls in checklist against document chunks
    
    Args:
        model: Loaded LLM model
        checklist: List of control dictionaries
        chunks: List of document chunks
        temp_folder: Path to temp folder for saving outputs
    
    Returns:
        Dictionary mapping control_id to analysis results
    """
    
    results = {}
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Storage for raw LLM outputs
    raw_outputs = {}
    
    for idx, control in enumerate(checklist):
        control_id = control.get('control_id', f"control_{idx}")
        control_name = control.get('control_name', 'Unknown Control')
        
        status_text.text(f"Analyzing: {control_name} ({idx + 1}/{len(checklist)})")
        
        # Analyze this control
        control_result = analyze_single_control(
            model=model,
            control=control,
            chunks=chunks
        )
        
        # Add control metadata
        control_result['control_id'] = control_id
        control_result['control_name'] = control_name
        
        results[control_id] = control_result
        
        # Store raw outputs
        raw_outputs[control_id] = control_result.get('raw_chunk_results', [])
        
        # Update progress
        progress_bar.progress((idx + 1) / len(checklist))
    
    status_text.text("✓ All controls analyzed")
    
    # Save raw LLM outputs
    raw_file = Path(temp_folder) / "llm_raw_outputs.json"
    raw_file.write_text(
        json.dumps(raw_outputs, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )
    
    return results

def analyze_single_control(model, control: Dict, chunks: List[Dict]) -> Dict:
    """
    Analyze a single control across all relevant chunks
    
    Args:
        model: Loaded LLM model
        control: Control dictionary
        chunks: List of document chunks
    
    Returns:
        Aggregated analysis result
    """
    
    control_name = control.get('control_name', '')
    requirement_text = control.get('requirement_text', '')
    keywords = control.get('keywords', [])
    
    chunk_results = []
    
    for chunk in chunks:
        chunk_text = chunk.get('text', '')
        chunk_id = chunk.get('chunk_id')
        
        # Keyword pre-filter
        if not keyword_precheck(chunk_text, keywords):
            continue
        
        # Build prompt
        prompt = build_analysis_prompt(
            control_name=control_name,
            requirement_text=requirement_text,
            policy_text=chunk_text
        )
        
        # Run LLM inference
        llm_response = run_llm_inference(model, prompt)
        
        # Parse response
        parsed_result = parse_llm_response(llm_response)
        
        # Add chunk metadata
        parsed_result['chunk_id'] = chunk_id
        parsed_result['raw_response'] = llm_response
        
        chunk_results.append(parsed_result)
    
    # Aggregate results across chunks
    aggregated = aggregate_control_results(chunk_results)
    
    return aggregated
