"""
LLM Model Loading Module
Handles loading and caching of local GGUF models
"""
import streamlit as st
from ctransformers import AutoModelForCausalLM
from pathlib import Path

@st.cache_resource
def load_llm_model(model_path: str):
    """
    Load local GGUF model with caching
    
    Args:
        model_path: Path to GGUF model file
    
    Returns:
        Loaded model instance
    """
    
    if not Path(model_path).exists():
        raise FileNotFoundError(f"Model not found at: {model_path}")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        model_type="llama",
        temperature=0.2,
        max_new_tokens=300,
        context_length=2048
    )
    
    return model

def unload_model():
    """Clear cached model from memory"""
    st.cache_resource.clear()
