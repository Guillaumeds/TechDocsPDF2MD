#!/usr/bin/env python3
"""
Page Header Removal Analysis Script
Analyzes the effectiveness of page header removal and provides detailed statistics.
"""

import re
from pathlib import Path

def analyze_page_headers(file_path: str):
    """Analyze page headers in the markdown file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"❌ ERROR: File not found: {file_path}")
        return
    
    lines = content.split('\n')
    
    # Analysis results
    results = {
        'total_headers': 0,
        'appendix_headers': [],
        'page_header_patterns': [],
        'legitimate_appendix_headers': [],
        'removed_count': 0,
        'remaining_problematic': []
    }
    
    # Patterns that indicate page headers (problematic)
    page_header_patterns = [
        r'^#+\s*Appendix\s+[A-Z0-9]+\s*:?\s*A Risk-Based Approach to Compliant GxP Computerized Systems\s*$',
        r'^#+\s*Appendix\s+[A-Z0-9]+\s+A Risk-Based Approach to Compliant GxP Computerized Systems\s*$'
    ]
    
    # Track all headers
    for line_num, line in enumerate(lines, 1):
        if line.startswith('#'):
            results['total_headers'] += 1
            
            # Check if it's an Appendix header
            if 'appendix' in line.lower():
                results['appendix_headers'].append({
                    'line': line_num,
                    'header': line,
                    'level': len(line) - len(line.lstrip('#'))
                })
                
                # Check if it matches problematic page header patterns
                is_page_header = False
                for pattern in page_header_patterns:
                    if re.match(pattern, line, re.IGNORECASE):
                        results['page_header_patterns'].append({
                            'line': line_num,
                            'header': line,
                            'pattern': pattern
                        })
                        is_page_header = True
                        break
                
                if not is_page_header:
                    # This is a legitimate appendix header
                    results['legitimate_appendix_headers'].append({
                        'line': line_num,
                        'header': line
                    })
    
    # Count remaining problematic headers
    results['remaining_problematic'] = results['page_header_patterns']
    
    return results

def generate_analysis_report(results):
    """Generate detailed analysis report."""
    report = []
    report.append("=" * 80)
    report.append("PAGE HEADER REMOVAL ANALYSIS REPORT")
    report.append("=" * 80)
    report.append("")
    
    # Overall statistics
    report.append("📊 OVERALL STATISTICS:")
    report.append(f"   📋 Total headers found: {results['total_headers']}")
    report.append(f"   📑 Total appendix headers: {len(results['appendix_headers'])}")
    report.append(f"   ✅ Legitimate appendix headers: {len(results['legitimate_appendix_headers'])}")
    report.append(f"   ❌ Remaining problematic headers: {len(results['remaining_problematic'])}")
    report.append("")
    
    # Success metrics
    total_appendix = len(results['appendix_headers'])
    legitimate = len(results['legitimate_appendix_headers'])
    problematic = len(results['remaining_problematic'])
    
    if total_appendix > 0:
        success_rate = (legitimate / total_appendix) * 100
        report.append(f"🎯 SUCCESS RATE: {success_rate:.1f}% of appendix headers are legitimate")
        report.append("")
    
    # Legitimate appendix headers (these should remain)
    if results['legitimate_appendix_headers']:
        report.append("✅ LEGITIMATE APPENDIX HEADERS (Correctly Preserved):")
        for header in results['legitimate_appendix_headers']:
            report.append(f"   Line {header['line']:4d}: {header['header']}")
        report.append("")
    
    # Remaining problematic headers (these should have been removed)
    if results['remaining_problematic']:
        report.append("❌ REMAINING PROBLEMATIC HEADERS (Should be removed):")
        for header in results['remaining_problematic']:
            report.append(f"   Line {header['line']:4d}: {header['header']}")
        report.append("")
    else:
        report.append("🎉 NO PROBLEMATIC PAGE HEADERS FOUND!")
        report.append("   All repetitive page headers have been successfully removed.")
        report.append("")
    
    # Pattern analysis
    report.append("🔍 PATTERN ANALYSIS:")
    if results['page_header_patterns']:
        report.append("   Found headers matching page header patterns:")
        for header in results['page_header_patterns']:
            report.append(f"   Line {header['line']:4d}: {header['header'][:60]}...")
    else:
        report.append("   ✅ No headers match problematic page header patterns")
    
    report.append("")
    report.append("=" * 80)
    
    # Final assessment
    if len(results['remaining_problematic']) == 0:
        report.append("🎉 FINAL RESULT: PAGE HEADER REMOVAL SUCCESSFUL!")
        report.append("   All repetitive page headers have been cleaned up.")
    else:
        report.append("⚠️  FINAL RESULT: Some page headers still need attention.")
        report.append(f"   {len(results['remaining_problematic'])} problematic headers remain.")
    
    report.append("=" * 80)
    
    return '\n'.join(report)

def main():
    """Main analysis function."""
    print("🔍 Analyzing page header removal effectiveness...")
    
    file_path = "output/gamp5_full_document.md"
    results = analyze_page_headers(file_path)
    
    if results:
        report = generate_analysis_report(results)
        print(report)
        
        # Save results
        import json
        output_file = "output/page_header_analysis.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📁 Detailed analysis saved to: {output_file}")

if __name__ == "__main__":
    main()
