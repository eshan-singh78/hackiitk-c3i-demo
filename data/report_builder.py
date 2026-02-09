"""
Report Generation Module
Generates downloadable reports in various formats
"""
import json
from datetime import datetime
from typing import Dict

def generate_text_report(results: Dict) -> str:
    """
    Generate human-readable text report
    
    Args:
        results: Analysis results dictionary
    
    Returns:
        Formatted text report
    """
    
    report = []
    report.append("=" * 70)
    report.append("CYBERSECURITY POLICY GAP ANALYSIS REPORT")
    report.append("=" * 70)
    report.append("")
    
    # Metadata
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Document: {results.get('file_name', 'Unknown')}")
    report.append(f"Framework: {results.get('checklist_name', 'Unknown')}")
    report.append(f"Controls Analyzed: {results.get('num_controls', 0)}")
    report.append("")
    
    # Summary
    report.append("-" * 70)
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 70)
    
    analysis_results = results.get('analysis_results', {})
    total = len(analysis_results)
    covered = sum(1 for r in analysis_results.values() if r.get('coverage') == 'YES')
    partial = sum(1 for r in analysis_results.values() if r.get('coverage') == 'PARTIAL')
    missing = total - covered - partial
    
    overall_score = (covered + partial * 0.5) / total * 100 if total > 0 else 0
    
    report.append(f"Overall Coverage Score: {overall_score:.1f}%")
    report.append(f"Fully Covered Controls: {covered}/{total}")
    report.append(f"Partially Covered Controls: {partial}/{total}")
    report.append(f"Not Covered Controls: {missing}/{total}")
    report.append("")
    
    # Detailed Findings
    report.append("-" * 70)
    report.append("DETAILED FINDINGS")
    report.append("-" * 70)
    report.append("")
    
    for control_id, result in analysis_results.items():
        report.append(f"Control: {result.get('control_name', control_id)}")
        report.append(f"ID: {control_id}")
        report.append(f"Coverage: {result.get('coverage', 'UNKNOWN')}")
        report.append("")
        
        # Missing elements
        missing_elements = result.get('missing_elements', [])
        if missing_elements:
            report.append("Missing Elements:")
            for elem in missing_elements:
                report.append(f"  - {elem}")
            report.append("")
        
        # Suggestions
        suggestion = result.get('suggested_policy_text', '')
        reviewed = result.get('reviewed_text', '')
        
        if reviewed:
            report.append("Reviewed Policy Suggestion:")
            report.append(reviewed)
            report.append(f"Approved: {result.get('approved', False)}")
            report.append(f"Impact: {result.get('impact', 'N/A')}")
        elif suggestion:
            report.append("AI-Generated Suggestion:")
            report.append(suggestion)
        
        report.append("")
        report.append("-" * 70)
        report.append("")
    
    return "\n".join(report)

def generate_json_report(results: Dict) -> str:
    """
    Generate JSON report
    
    Args:
        results: Analysis results dictionary
    
    Returns:
        JSON string
    """
    
    report_data = {
        'metadata': {
            'generated_at': datetime.now().isoformat(),
            'file_name': results.get('file_name'),
            'file_hash': results.get('file_hash'),
            'checklist_name': results.get('checklist_name'),
            'num_controls': results.get('num_controls'),
            'num_chunks': results.get('num_chunks')
        },
        'summary': calculate_summary(results),
        'controls': results.get('analysis_results', {}),
        'config': results.get('config', {})
    }
    
    return json.dumps(report_data, indent=2, ensure_ascii=False)

def calculate_summary(results: Dict) -> Dict:
    """Calculate summary statistics"""
    
    analysis_results = results.get('analysis_results', {})
    total = len(analysis_results)
    
    if total == 0:
        return {
            'total_controls': 0,
            'covered': 0,
            'partial': 0,
            'missing': 0,
            'coverage_score': 0.0
        }
    
    covered = sum(1 for r in analysis_results.values() if r.get('coverage') == 'YES')
    partial = sum(1 for r in analysis_results.values() if r.get('coverage') == 'PARTIAL')
    missing = total - covered - partial
    
    coverage_score = (covered + partial * 0.5) / total * 100
    
    return {
        'total_controls': total,
        'covered': covered,
        'partial': partial,
        'missing': missing,
        'coverage_score': round(coverage_score, 2)
    }
