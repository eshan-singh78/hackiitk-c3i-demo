"""
Results Display UI Component
Renders analysis results and human review interface
"""
import streamlit as st
import json
from pathlib import Path

def render_results(results: dict, config: dict):
    """Render complete results dashboard"""
    
    st.markdown("---")
    st.header("📊 Analysis Results")
    
    # Coverage Summary Metrics
    render_coverage_summary(results)
    
    # Control Coverage Table
    render_coverage_table(results)
    
    # Missing Controls Details
    render_missing_controls(results)
    
    # Human Review Section
    if config['enable_human_review']:
        reviewed_results = render_human_review(results)
    else:
        reviewed_results = results
    
    # Download Reports
    render_download_section(reviewed_results, results.get('temp_folder'))

def render_coverage_summary(results: dict):
    """Render coverage metrics"""
    st.subheader("📈 Coverage Summary")
    
    analysis_results = results.get('analysis_results', {})
    total = len(analysis_results)
    
    if total == 0:
        st.warning("No controls analyzed")
        return
    
    covered = sum(1 for r in analysis_results.values() if r.get('coverage') == 'YES')
    partial = sum(1 for r in analysis_results.values() if r.get('coverage') == 'PARTIAL')
    missing = total - covered - partial
    
    overall_score = (covered + partial * 0.5) / total * 100 if total > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Overall Coverage", f"{overall_score:.1f}%")
    with col2:
        st.metric("✅ Fully Covered", f"{covered}/{total}")
    with col3:
        st.metric("⚠️ Partially Covered", f"{partial}/{total}")
    with col4:
        st.metric("❌ Not Covered", f"{missing}/{total}")

def render_coverage_table(results: dict):
    """Render control coverage table"""
    st.subheader("📋 Control Coverage Details")
    
    analysis_results = results.get('analysis_results', {})
    
    if not analysis_results:
        st.info("No analysis results available")
        return
    
    # Build table data
    table_data = []
    for control_id, result in analysis_results.items():
        status_icon = {
            'YES': '✅',
            'PARTIAL': '⚠️',
            'NO': '❌'
        }.get(result.get('coverage', 'NO'), '❓')
        
        table_data.append({
            'Control ID': control_id,
            'Control Name': result.get('control_name', 'Unknown'),
            'Coverage': result.get('coverage', 'NO'),
            'Status': status_icon
        })
    
    st.table(table_data)

def render_missing_controls(results: dict):
    """Render missing controls and suggestions"""
    st.subheader("🔍 Gap Analysis & Suggestions")
    
    analysis_results = results.get('analysis_results', {})
    
    for control_id, result in analysis_results.items():
        if result.get('coverage') != 'YES':
            with st.expander(f"{result.get('control_name', control_id)} - {result.get('coverage', 'NO')}"):
                
                # Missing elements
                missing = result.get('missing_elements', [])
                if missing:
                    st.markdown("**Missing Elements:**")
                    for elem in missing:
                        st.markdown(f"- {elem}")
                
                # AI Suggestion
                suggestion = result.get('suggested_policy_text', '')
                if suggestion:
                    st.markdown("**AI-Generated Policy Suggestion:**")
                    st.info(suggestion)

def render_human_review(results: dict) -> dict:
    """Render human review interface and collect feedback"""
    st.subheader("👤 Human Review & Approval")
    
    st.markdown("Review and modify AI-generated suggestions before finalizing the report.")
    
    analysis_results = results.get('analysis_results', {})
    reviewed_results = results.copy()
    
    for control_id, result in analysis_results.items():
        if result.get('coverage') != 'YES' and result.get('suggested_policy_text'):
            
            with st.expander(f"Review: {result.get('control_name', control_id)}"):
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    # Editable text area
                    reviewed_text = st.text_area(
                        "Policy Suggestion",
                        value=result.get('suggested_policy_text', ''),
                        height=150,
                        key=f"review_{control_id}"
                    )
                
                with col2:
                    # Approval checkbox
                    approved = st.checkbox(
                        "Approve",
                        value=False,
                        key=f"approve_{control_id}"
                    )
                    
                    # Impact rating
                    impact = st.selectbox(
                        "Impact",
                        options=['Low', 'Medium', 'High', 'Critical'],
                        key=f"impact_{control_id}"
                    )
                
                # Update results with review
                reviewed_results['analysis_results'][control_id]['reviewed_text'] = reviewed_text
                reviewed_results['analysis_results'][control_id]['approved'] = approved
                reviewed_results['analysis_results'][control_id]['impact'] = impact
    
    return reviewed_results

def render_download_section(results: dict, temp_folder: str):
    """Render download buttons for reports"""
    st.markdown("---")
    st.subheader("📥 Download Reports")
    
    col1, col2, col3 = st.columns(3)
    
    # Text Report
    with col1:
        from data.report_builder import generate_text_report
        text_report = generate_text_report(results)
        st.download_button(
            label="📄 Download Text Report",
            data=text_report,
            file_name="policy_gap_analysis.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    # JSON Report
    with col2:
        from data.report_builder import generate_json_report
        json_report = generate_json_report(results)
        st.download_button(
            label="📊 Download JSON Report",
            data=json_report,
            file_name="policy_gap_analysis.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Temp Folder Info
    with col3:
        if temp_folder and Path(temp_folder).exists():
            st.info(f"**Temp Files:**\n`{temp_folder}`")
