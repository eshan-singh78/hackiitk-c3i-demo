"""
Sidebar Configuration UI Component
Handles all sidebar settings and configuration
"""
import streamlit as st
from pathlib import Path

def render_sidebar() -> dict:
    """Render sidebar and return configuration dictionary"""
    
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model Configuration
        st.subheader("🤖 LLM Model")
        model_path = st.text_input(
            "Model Path",
            value="./model/model.gguf",
            help="Path to local GGUF model file"
        )
        
        # Checklist Selection
        st.subheader("📋 Compliance Framework")
        
        checklist_source = st.radio(
            "Checklist Source",
            options=["Upload Document", "Use from Folder"],
            help="Choose how to provide the compliance checklist"
        )
        
        checklist_file = None
        checklist_path = None
        
        if checklist_source == "Upload Document":
            checklist_file = st.file_uploader(
                "Upload Checklist Document",
                type=['txt', 'pdf', 'docx'],
                help="Upload compliance framework document (NIST, ISO, etc.)",
                key="checklist_uploader"
            )
        else:
            # Use from folder
            checklist_dir = Path("checklist_docs")
            checklist_files = []
            
            if checklist_dir.exists():
                checklist_files = sorted([
                    f.name for f in checklist_dir.iterdir() 
                    if f.suffix.lower() in ['.txt', '.pdf', '.docx']
                ])
            
            if checklist_files:
                selected_checklist = st.selectbox(
                    "Select Checklist",
                    options=checklist_files,
                    help="Choose from available checklist documents"
                )
                checklist_path = checklist_dir / selected_checklist
            else:
                st.warning("No checklists found in checklist_docs/")
                checklist_path = None
        
        # OCR Settings
        st.subheader("🔍 OCR Settings")
        enable_ocr = st.checkbox(
            "Enable OCR Fallback",
            value=True,
            help="Use OCR for scanned PDFs and images"
        )
        
        ocr_threshold = st.slider(
            "OCR Trigger Threshold",
            min_value=10,
            max_value=200,
            value=50,
            help="Minimum characters before triggering OCR"
        )
        
        # Chunking Settings
        st.subheader("📝 Text Processing")
        chunk_size = st.number_input(
            "Chunk Size",
            min_value=500,
            max_value=3000,
            value=1500,
            step=100,
            help="Characters per chunk"
        )
        
        chunk_overlap = st.number_input(
            "Chunk Overlap",
            min_value=0,
            max_value=500,
            value=200,
            step=50,
            help="Overlapping characters between chunks"
        )
        
        # Temp Folder Settings
        st.subheader("💾 Storage")
        max_temp_runs = st.number_input(
            "Max Temp Runs to Keep",
            min_value=1,
            max_value=50,
            value=10,
            help="Number of analysis runs to retain"
        )
        
        # Human-in-the-Loop
        st.subheader("👤 Review Options")
        enable_human_review = st.checkbox(
            "Enable Human Review",
            value=True,
            help="Allow manual review of AI suggestions"
        )
        
        st.markdown("---")
        st.markdown("**Status**")
        
        # Show model status
        if Path(model_path).exists():
            st.success("✓ Model found")
        else:
            st.error("✗ Model not found")
        
        # Show checklist status
        if checklist_file:
            st.success(f"✓ Checklist uploaded: {checklist_file.name}")
        elif checklist_path and Path(checklist_path).exists():
            st.success("✓ Checklist selected")
        else:
            st.warning("⚠ No checklist selected")
    
    return {
        'model_path': model_path,
        'checklist_source': checklist_source,
        'checklist_file': checklist_file,
        'checklist_path': str(checklist_path) if checklist_path else None,
        'enable_ocr': enable_ocr,
        'ocr_threshold': ocr_threshold,
        'chunk_size': chunk_size,
        'chunk_overlap': chunk_overlap,
        'max_temp_runs': max_temp_runs,
        'enable_human_review': enable_human_review
    }
