"""
Main Streamlit Application Entry Point
Orchestrates UI and application flow
"""
import streamlit as st
from pathlib import Path

from ui.sidebar_config import render_sidebar
from ui.results_view import render_results
from core.orchestrator import run_analysis
from utils.temp_manager import cleanup_old_runs

def main():
    st.set_page_config(
        page_title="Local LLM Policy Gap Analyzer",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🔒 Local LLM Policy Gap Analyzer")
    st.markdown("Analyze cybersecurity policies against compliance frameworks using a local LLM")
    
    # Cleanup old temp runs on startup
    cleanup_old_runs(max_runs=10)
    
    # Render sidebar and get configuration
    config = render_sidebar()
    
    # File upload section
    st.markdown("---")
    st.subheader("📄 Upload Policy Document")
    
    uploaded_file = st.file_uploader(
        "Choose a policy document",
        type=['txt', 'pdf', 'docx', 'png', 'jpg', 'jpeg'],
        help="Upload your organization's cybersecurity policy document"
    )
    
    if uploaded_file:
        st.success(f"✓ Loaded: {uploaded_file.name}")
        
        # Display file info
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**File Type:** {uploaded_file.name.split('.')[-1].upper()}")
        with col2:
            st.info(f"**File Size:** {uploaded_file.size / 1024:.1f} KB")
        
        # Run analysis button
        if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
            
            # Validate model path
            if not Path(config['model_path']).exists():
                st.error(f"❌ Model not found at: {config['model_path']}")
                st.info("Please download a GGUF model and update the path in the sidebar")
                return
            
            # Validate checklist
            if not config['checklist_file'] and not config['checklist_path']:
                st.error("❌ No checklist provided. Please upload or select a checklist document.")
                return
            
            if config['checklist_path'] and not Path(config['checklist_path']).exists():
                st.error(f"❌ Checklist not found at: {config['checklist_path']}")
                return
            
            # Run the analysis orchestration
            try:
                results = run_analysis(uploaded_file, config)
                
                # Render results
                if results:
                    render_results(results, config)
                    
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                with st.expander("Error Details"):
                    st.exception(e)
    else:
        st.info("👆 Upload a policy document to begin analysis")
        
        # Show available checklists
        st.markdown("---")
        st.subheader("📋 Available Checklist Documents")
        checklist_dir = Path("checklist_docs")
        if checklist_dir.exists():
            checklists = list(checklist_dir.glob("*"))
            checklists = [c for c in checklists if c.suffix.lower() in ['.txt', '.pdf', '.docx']]
            if checklists:
                for cl in checklists:
                    st.markdown(f"- {cl.name}")
            else:
                st.info("No checklist documents found. Upload a checklist or add documents to /checklist_docs folder")
        else:
            st.info("Upload a checklist document to begin")

if __name__ == "__main__":
    main()
