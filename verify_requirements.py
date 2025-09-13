#!/usr/bin/env python3
"""
Comprehensive Requirements Verification Script
Checks if all PDF to Markdown conversion requirements were met.
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Any

def load_markdown_file(file_path: str) -> str:
    """Load the markdown file content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"❌ ERROR: File not found: {file_path}")
        return ""

def check_header_levels(content: str) -> Dict[str, Any]:
    """Check if header levels match numbering depth correctly."""
    lines = content.split('\n')
    results = {
        'correct_headers': [],
        'incorrect_headers': [],
        'step_headers': [],
        'total_headers': 0,
        'correct_count': 0,
        'incorrect_count': 0
    }
    
    for line_num, line in enumerate(lines, 1):
        if line.startswith('#'):
            results['total_headers'] += 1
            
            # Extract header level and content
            header_match = re.match(r'^(#+)\s*(.+)$', line)
            if not header_match:
                continue
                
            hash_count = len(header_match.group(1))
            header_content = header_match.group(2).strip()
            
            # Check if it's a numbered header
            numbered_match = re.match(r'^(\d+(?:\.\d+)*)', header_content)
            
            if numbered_match:
                # It's a numbered header - check if level matches numbering depth
                number_part = numbered_match.group(1)
                expected_level = number_part.count('.') + 1
                
                if hash_count == expected_level:
                    results['correct_headers'].append({
                        'line': line_num,
                        'header': line,
                        'expected_level': expected_level,
                        'actual_level': hash_count
                    })
                    results['correct_count'] += 1
                else:
                    results['incorrect_headers'].append({
                        'line': line_num,
                        'header': line,
                        'expected_level': expected_level,
                        'actual_level': hash_count,
                        'issue': f"Expected {expected_level} #'s, got {hash_count}"
                    })
                    results['incorrect_count'] += 1
            
            elif 'step' in header_content.lower():
                # It's a Step header - should be one level under previous numbered
                results['step_headers'].append({
                    'line': line_num,
                    'header': line,
                    'level': hash_count
                })
    
    return results

def check_page_breaks(content: str) -> Dict[str, Any]:
    """Check if page breaks are in correct format: Page X\\n---\\nPage Y"""
    results = {
        'correct_breaks': [],
        'incorrect_breaks': [],
        'total_breaks': 0,
        'correct_count': 0,
        'incorrect_count': 0
    }
    
    # Pattern for correct page breaks
    correct_pattern = r'Page (\d+)\n---\nPage (\d+)'
    correct_matches = re.finditer(correct_pattern, content)
    
    for match in correct_matches:
        page1, page2 = match.groups()
        results['correct_breaks'].append({
            'pages': f"{page1} -> {page2}",
            'format': 'Page X\\n---\\nPage Y',
            'position': match.start()
        })
        results['correct_count'] += 1
    
    # Pattern for incorrect page breaks (old format)
    incorrect_pattern = r'Page (\d+)Page (\d+)'
    incorrect_matches = re.finditer(incorrect_pattern, content)
    
    for match in incorrect_matches:
        page1, page2 = match.groups()
        results['incorrect_breaks'].append({
            'pages': f"{page1}Page{page2}",
            'format': 'Page XPage Y (INCORRECT)',
            'position': match.start()
        })
        results['incorrect_count'] += 1
    
    results['total_breaks'] = results['correct_count'] + results['incorrect_count']
    
    return results

def check_html_tables(content: str) -> Dict[str, Any]:
    """Check if tables are converted to HTML format."""
    results = {
        'html_tables': [],
        'markdown_tables': [],
        'html_count': 0,
        'markdown_count': 0
    }
    
    # Find HTML tables
    html_table_pattern = r'<table>.*?</table>'
    html_matches = re.finditer(html_table_pattern, content, re.DOTALL)
    
    for match in html_matches:
        results['html_tables'].append({
            'position': match.start(),
            'preview': match.group(0)[:100] + '...' if len(match.group(0)) > 100 else match.group(0)
        })
        results['html_count'] += 1
    
    # Find remaining markdown tables
    markdown_table_pattern = r'\|[^\n]*\|\n\|[-\s|:]*\|\n(?:\|[^\n]*\|\n?)+'
    markdown_matches = re.finditer(markdown_table_pattern, content)
    
    for match in markdown_matches:
        results['markdown_tables'].append({
            'position': match.start(),
            'preview': match.group(0)[:100] + '...' if len(match.group(0)) > 100 else match.group(0)
        })
        results['markdown_count'] += 1
    
    return results

def check_mermaid_diagrams(content: str) -> Dict[str, Any]:
    """Check for Mermaid diagram conversions."""
    results = {
        'mermaid_diagrams': [],
        'count': 0
    }
    
    # Pattern for Mermaid diagrams
    mermaid_pattern = r'```mermaid\n.*?\n```'
    matches = re.finditer(mermaid_pattern, content, re.DOTALL)
    
    for match in matches:
        results['mermaid_diagrams'].append({
            'position': match.start(),
            'preview': match.group(0)[:200] + '...' if len(match.group(0)) > 200 else match.group(0)
        })
        results['count'] += 1
    
    return results

def check_formatting_elements(content: str) -> Dict[str, Any]:
    """Check various markdown formatting elements."""
    results = {
        'bold': len(re.findall(r'\*\*[^*]+\*\*', content)),
        'italic': len(re.findall(r'\*[^*]+\*', content)),
        'bullet_points': len(re.findall(r'^\s*[-*+]\s+', content, re.MULTILINE)),
        'numbered_lists': len(re.findall(r'^\s*\d+\.\s+', content, re.MULTILINE)),
        'code': len(re.findall(r'`[^`]+`', content)),
        'blockquotes': len(re.findall(r'^>\s+', content, re.MULTILINE)),
        'links': len(re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)),
        'superscripts': len(re.findall(r'\^[^^]+\^', content)),
        'subscripts': len(re.findall(r'~[^~]+~', content))
    }
    
    return results

def generate_report(results: Dict[str, Any]) -> str:
    """Generate a comprehensive verification report."""
    report = []
    report.append("=" * 80)
    report.append("COMPREHENSIVE REQUIREMENTS VERIFICATION REPORT")
    report.append("=" * 80)
    report.append("")
    
    # Header Level Verification
    header_results = results['headers']
    report.append("📋 HEADER LEVEL VERIFICATION:")
    report.append(f"   ✅ Correct headers: {header_results['correct_count']}")
    report.append(f"   ❌ Incorrect headers: {header_results['incorrect_count']}")
    report.append(f"   📊 Total headers: {header_results['total_headers']}")
    report.append(f"   🎯 Step headers found: {len(header_results['step_headers'])}")
    
    if header_results['incorrect_count'] > 0:
        report.append("   ⚠️  INCORRECT HEADERS:")
        for header in header_results['incorrect_headers'][:5]:  # Show first 5
            report.append(f"      Line {header['line']}: {header['header'][:60]}...")
            report.append(f"      Issue: {header['issue']}")
    
    report.append("")
    
    # Page Break Verification
    page_results = results['page_breaks']
    report.append("📄 PAGE BREAK VERIFICATION:")
    report.append(f"   ✅ Correct format: {page_results['correct_count']}")
    report.append(f"   ❌ Incorrect format: {page_results['incorrect_count']}")
    report.append(f"   📊 Total page breaks: {page_results['total_breaks']}")
    
    if page_results['incorrect_count'] > 0:
        report.append("   ⚠️  INCORRECT PAGE BREAKS:")
        for pb in page_results['incorrect_breaks'][:3]:
            report.append(f"      {pb['pages']} - {pb['format']}")
    
    report.append("")
    
    # Table Verification
    table_results = results['tables']
    report.append("📋 TABLE CONVERSION VERIFICATION:")
    report.append(f"   ✅ HTML tables: {table_results['html_count']}")
    report.append(f"   ⚠️  Remaining markdown tables: {table_results['markdown_count']}")
    
    report.append("")
    
    # Mermaid Verification
    mermaid_results = results['mermaid']
    report.append("🎨 MERMAID DIAGRAM VERIFICATION:")
    report.append(f"   ✅ Mermaid diagrams found: {mermaid_results['count']}")
    
    report.append("")
    
    # Formatting Elements
    format_results = results['formatting']
    report.append("🎯 FORMATTING ELEMENTS VERIFICATION:")
    report.append(f"   📝 Bold elements: {format_results['bold']}")
    report.append(f"   📝 Italic elements: {format_results['italic']}")
    report.append(f"   📝 Bullet points: {format_results['bullet_points']}")
    report.append(f"   📝 Numbered lists: {format_results['numbered_lists']}")
    report.append(f"   📝 Code elements: {format_results['code']}")
    report.append(f"   📝 Blockquotes: {format_results['blockquotes']}")
    report.append(f"   📝 Links: {format_results['links']}")
    report.append(f"   📝 Superscripts: {format_results['superscripts']}")
    report.append(f"   📝 Subscripts: {format_results['subscripts']}")
    
    report.append("")
    report.append("=" * 80)
    
    # Overall Assessment
    total_issues = (header_results['incorrect_count'] + 
                   page_results['incorrect_count'] + 
                   table_results['markdown_count'])
    
    if total_issues == 0:
        report.append("🎉 OVERALL RESULT: ALL REQUIREMENTS MET SUCCESSFULLY!")
    else:
        report.append(f"⚠️  OVERALL RESULT: {total_issues} ISSUES FOUND")
    
    report.append("=" * 80)
    
    return '\n'.join(report)

def main():
    """Main verification function."""
    print("🔍 Starting comprehensive requirements verification...")
    
    # Load the markdown file
    file_path = "output/gamp5_full_document.md"
    content = load_markdown_file(file_path)
    
    if not content:
        return
    
    print("📊 Analyzing document structure and formatting...")
    
    # Run all verification checks
    results = {
        'headers': check_header_levels(content),
        'page_breaks': check_page_breaks(content),
        'tables': check_html_tables(content),
        'mermaid': check_mermaid_diagrams(content),
        'formatting': check_formatting_elements(content)
    }
    
    # Generate and display report
    report = generate_report(results)
    print(report)
    
    # Save detailed results to JSON
    output_file = "output/requirements_verification.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📁 Detailed results saved to: {output_file}")

if __name__ == "__main__":
    main()
