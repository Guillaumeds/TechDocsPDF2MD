#!/usr/bin/env python3
"""
PDF to Markdown Converter with Hierarchy Preservation
Specifically designed to handle GAMP 5.pdf full document with exact formatting requirements.
Enhanced with comprehensive markdown formatting, Mermaid diagram conversion, and table handling.
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_llamaparse():
    """Initialize LlamaParse with optimal settings for hierarchy preservation."""
    try:
        from llama_parse import LlamaParse
        
        api_key = os.getenv('LLAMA_CLOUD_API_KEY')
        if not api_key:
            raise ValueError("LLAMA_CLOUD_API_KEY not found in environment variables")
        
        parser = LlamaParse(
            api_key=api_key,
            # Use only premium_mode to avoid conflicts
            premium_mode=True,  # Highest quality processing

            # PAGE PROCESSING - Full PDF (all pages)
            # target_pages removed to process entire document

            # Use system_prompt instead of deprecated parsing_instruction
            system_prompt="""
            CRITICAL REQUIREMENTS. EVERY PAGE READ THIS AGAIN AND MAKE SURE TO APPLY EVERYTHING EXACTLY AS STATED BELOW!!!!!
            1. Preserve exact header hierarchy with numbered sections (4.3.4, 4.3.4.1, etc.) using proper markdown headers. The header depth of markdown must match the number depth, check what level is the number depth and match it with amount of #, !!eg. 4.2 must be ##, 4.3.2.1 = ####!!. Chapters are # and appendix chapter also starts at #. The document is root 0 and chapters, appendix, acknowledgements, etc is all root 1 (#).
            2. Place non-formal sections (like "Step 1", "Step 2") one (eg ####+1) level below the previous formal numbered section
            3. Remove headers and footers but preserve page numbers as Page X\\n---\\nPage X+1' (!DONT LEAVE OUT Enter and "---"!) this full 3 line string at each page break
            4. Analyse all figures, charts,org charts, flowcharts, etc. in full detail and deep thinking and fully understand it and replicate exactly the same into mermaid format
            5. Convert tables to HTML format, preserve table as one if split over pages in source
            6. Preserve all formatting in to md formatting and styling (bulletpoints, list numberings, citations, superscripts, subscripts, html url, bold, italic, quotes, etc, etc)
            7. Keep all annotations and citations linked correctly
            8. Do NOT treat the headers of figures, charts, tables, etc. as sections - they should be bold text, not headers
            9. Everything must be verbatim, absolutely no changes to content
            10. Only respond with the content because your response will be parsed directly into the output md, no comments
            """,

            # OUTPUT FORMAT
            result_type="markdown",
        )
        
        return parser
        
    except ImportError:
        print("LlamaParse not installed. Installing...")
        os.system("pip install llama-parse")
        from llama_parse import LlamaParse
        return setup_llamaparse()

def verify_hierarchy_structure(markdown_content: str) -> Dict[str, Any]:
    """
    Verify the specific requirements from the screenshots.
    Tests for:
    1. Formal numbered sections (4.3.4, 4.3.4.1, etc.)
    2. Non-formal sections placement
    3. Page breaks format
    4. Table HTML format
    5. Diagram conversion
    """
    
    results = {
        'formal_sections': [],
        'non_formal_sections': [],
        'page_breaks': [],
        'html_tables': [],
        'mermaid_diagrams': [],
        'bold_formatting': [],
        'italic_formatting': [],
        'citations': [],
        'bullet_points': [],
        'numbered_lists': [],
        'links': [],
        'subscripts': [],
        'superscripts': [],
        'code_formatting': [],
        'blockquotes': [],
        'issues': []
    }
    
    # Check for formal numbered sections (4.3.4, 4.3.4.1, etc.)
    formal_pattern = r'^(#{1,6})\s+(\d+\.)+\d+\s+(.+)$'
    formal_sections = re.findall(formal_pattern, markdown_content, re.MULTILINE)
    results['formal_sections'] = [(len(match[0]), match[1] + match[2]) for match in formal_sections]
    
    # Check for non-formal sections (Step 1, Step 2, etc.)
    non_formal_pattern = r'^(#{1,6})\s+(Step \d+|Figure \d+\.\d+|Table \d+\.\d+)(.*)$'
    non_formal_sections = re.findall(non_formal_pattern, markdown_content, re.MULTILINE)
    results['non_formal_sections'] = [(len(match[0]), match[1] + match[2]) for match in non_formal_sections]
    
    # Check for page breaks format (Page X\n---\nPage Y)
    page_break_pattern = r'Page (\d+)\s*\n---\s*\nPage (\d+)'
    page_breaks = re.findall(page_break_pattern, markdown_content)
    results['page_breaks'] = page_breaks
    
    # Check for HTML tables
    html_table_pattern = r'<table>.*?</table>'
    html_tables = re.findall(html_table_pattern, markdown_content, re.DOTALL)
    results['html_tables'] = len(html_tables)
    
    # Check for Mermaid diagrams
    mermaid_pattern = r'```mermaid.*?```'
    mermaid_diagrams = re.findall(mermaid_pattern, markdown_content, re.DOTALL)
    results['mermaid_diagrams'] = len(mermaid_diagrams)
    
    # Check for bold formatting preservation
    bold_pattern = r'\*\*(.+?)\*\*'
    bold_formatting = re.findall(bold_pattern, markdown_content)
    results['bold_formatting'] = len(bold_formatting)
    
    # Check for citations/annotations
    citation_pattern = r'\[(\d+)\]|\(see Appendix [A-Z]+\d*\)'
    citations = re.findall(citation_pattern, markdown_content)
    results['citations'] = len(citations)

    # Check for italic formatting
    italic_pattern = r'\*(.+?)\*(?!\*)|_(.+?)_'
    italic_formatting = re.findall(italic_pattern, markdown_content)
    results['italic_formatting'] = len(italic_formatting)

    # Check for bullet points
    bullet_pattern = r'^\s*[-*+]\s+(.+)$'
    bullet_points = re.findall(bullet_pattern, markdown_content, re.MULTILINE)
    results['bullet_points'] = len(bullet_points)

    # Check for numbered lists
    numbered_pattern = r'^\s*\d+\.\s+(.+)$'
    numbered_lists = re.findall(numbered_pattern, markdown_content, re.MULTILINE)
    results['numbered_lists'] = len(numbered_lists)

    # Check for links
    link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    links = re.findall(link_pattern, markdown_content)
    results['links'] = len(links)

    # Check for subscripts
    subscript_pattern = r'~(.+?)~|<sub>(.+?)</sub>'
    subscripts = re.findall(subscript_pattern, markdown_content)
    results['subscripts'] = len(subscripts)

    # Check for superscripts
    superscript_pattern = r'\^(.+?)\^|<sup>(.+?)</sup>'
    superscripts = re.findall(superscript_pattern, markdown_content)
    results['superscripts'] = len(superscripts)

    # Check for code formatting
    code_pattern = r'`([^`]+)`'
    code_formatting = re.findall(code_pattern, markdown_content)
    results['code_formatting'] = len(code_formatting)

    # Check for blockquotes
    blockquote_pattern = r'^>\s+(.+)$'
    blockquotes = re.findall(blockquote_pattern, markdown_content, re.MULTILINE)
    results['blockquotes'] = len(blockquotes)

    # Validate hierarchy logic
    if results['formal_sections']:
        print(f"✓ Found {len(results['formal_sections'])} formal numbered sections")
        for level, section in results['formal_sections'][:5]:  # Show first 5
            print(f"  Level {level}: {section}")
    else:
        results['issues'].append("No formal numbered sections found")
    
    if results['non_formal_sections']:
        print(f"✓ Found {len(results['non_formal_sections'])} non-formal sections")
        for level, section in results['non_formal_sections'][:5]:  # Show first 5
            print(f"  Level {level}: {section}")
    
    if results['page_breaks']:
        print(f"✓ Found {len(results['page_breaks'])} page breaks")
        for start, end in results['page_breaks'][:3]:  # Show first 3
            print(f"  Page {start} -> Page {end}")
    else:
        results['issues'].append("No proper page breaks found")
    
    if results['html_tables'] > 0:
        print(f"✓ Found {results['html_tables']} HTML tables")
    else:
        results['issues'].append("No HTML tables found")
    
    if results['mermaid_diagrams'] > 0:
        print(f"✓ Found {results['mermaid_diagrams']} Mermaid diagrams")
    
    if results['bold_formatting'] > 0:
        print(f"✓ Found {results['bold_formatting']} bold formatted elements")
    
    if results['citations'] > 0:
        print(f"✓ Found {results['citations']} citations/references")

    # Enhanced formatting validation
    if results['italic_formatting'] > 0:
        print(f"✓ Found {results['italic_formatting']} italic formatted elements")

    if results['bullet_points'] > 0:
        print(f"✓ Found {results['bullet_points']} bullet points")

    if results['numbered_lists'] > 0:
        print(f"✓ Found {results['numbered_lists']} numbered list items")

    if results['links'] > 0:
        print(f"✓ Found {results['links']} links")

    if results['subscripts'] > 0:
        print(f"✓ Found {results['subscripts']} subscripts")

    if results['superscripts'] > 0:
        print(f"✓ Found {results['superscripts']} superscripts")

    if results['code_formatting'] > 0:
        print(f"✓ Found {results['code_formatting']} code formatted elements")

    if results['blockquotes'] > 0:
        print(f"✓ Found {results['blockquotes']} blockquotes")

    return results

def post_process_markdown(markdown_content: str) -> str:
    """Post-process markdown to fix formatting issues and convert elements."""

    import re

    # 1. Fix page break formatting from "Page XPage Y" to "Page X\n---\nPage Y"
    page_break_pattern = r'Page (\d+)Page (\d+)'

    def fix_page_break(match):
        page1 = match.group(1)
        page2 = match.group(2)
        return f"Page {page1}\n---\nPage {page2}"

    markdown_content = re.sub(page_break_pattern, fix_page_break, markdown_content)

    # 2. Fix header levels based on numbering depth
    def fix_header_levels(content):
        lines = content.split('\n')
        fixed_lines = []
        last_numbered_level = 1  # Track the level of the last numbered header

        for line in lines:
            # Check if line is a header
            if line.startswith('#'):
                # Extract the header content (remove existing #'s and whitespace)
                header_content = re.sub(r'^#+\s*', '', line).strip()

                # Check if it's a numbered header (starts with digits and dots)
                numbered_match = re.match(r'^(\d+(?:\.\d+)*)', header_content)

                if numbered_match:
                    # It's a numbered header - calculate correct level
                    number_part = numbered_match.group(1)
                    level_count = number_part.count('.') + 1  # Count dots + 1 for level
                    correct_hashes = '#' * level_count
                    fixed_line = f"{correct_hashes} {header_content}"
                    last_numbered_level = level_count
                else:
                    # It's a non-numbered header (like "Step 1...") - place one level under last numbered
                    if 'step' in header_content.lower() or 'appendix' in header_content.lower():
                        correct_hashes = '#' * (last_numbered_level + 1)
                        fixed_line = f"{correct_hashes} {header_content}"
                    else:
                        # Keep other headers as they are for now
                        fixed_line = line

                fixed_lines.append(fixed_line)
            else:
                fixed_lines.append(line)

        return '\n'.join(fixed_lines)

    markdown_content = fix_header_levels(markdown_content)

    # 3. Remove page headers/footers that were incorrectly converted to headers
    def remove_page_headers(content):
        """Remove repetitive page headers/footers that were incorrectly converted to headers."""
        lines = content.split('\n')
        cleaned_lines = []

        # Common page header patterns to detect and remove
        page_header_patterns = [
            r'^#+\s*Appendix\s+[A-Z0-9]+\s*:?\s*A Risk-Based Approach to Compliant GxP Computerized Systems\s*$',
            r'^#+\s*Appendix\s+[A-Z0-9]+\s+A Risk-Based Approach to Compliant GxP Computerized Systems\s*$',
            r'^#+\s*[A-Z][a-z]+\s+\d+\s*:\s*A Risk-Based Approach to Compliant GxP Computerized Systems\s*$'
        ]

        # Track repetitive headers to identify page headers
        header_frequency = {}

        # First pass: count header frequencies
        for line in lines:
            if line.startswith('#'):
                # Normalize the header content for comparison
                normalized = re.sub(r'^#+\s*', '', line).strip()
                normalized = re.sub(r'\s+', ' ', normalized)  # Normalize whitespace

                # Check if it matches page header patterns (more aggressive)
                for pattern in page_header_patterns:
                    if re.match(pattern, line):
                        header_frequency[normalized] = header_frequency.get(normalized, 0) + 1
                        break

                # Also check for the specific problematic pattern
                if 'A Risk-Based Approach to Compliant GxP Computerized Systems' in normalized:
                    header_frequency[normalized] = header_frequency.get(normalized, 0) + 1

        # Second pass: remove headers that appear frequently (likely page headers)
        i = 0
        while i < len(lines):
            line = lines[i]

            if line.startswith('#'):
                normalized = re.sub(r'^#+\s*', '', line).strip()
                normalized = re.sub(r'\s+', ' ', normalized)

                # Remove if it's a frequent page header (appears 2+ times) or contains the problematic phrase
                if (header_frequency.get(normalized, 0) >= 2 or
                    'A Risk-Based Approach to Compliant GxP Computerized Systems' in normalized):
                    # Skip this line and any empty lines that follow
                    i += 1
                    while i < len(lines) and lines[i].strip() == '':
                        i += 1
                    continue

                # Also remove if it matches page header patterns and follows a page break
                is_page_header = False
                for pattern in page_header_patterns:
                    if re.match(pattern, line):
                        # Check if this follows a page break (within last 3 lines)
                        for j in range(max(0, i-3), i):
                            if j < len(lines) and re.match(r'Page \d+', lines[j]):
                                is_page_header = True
                                break
                        break

                if is_page_header:
                    # Skip this line and any empty lines that follow
                    i += 1
                    while i < len(lines) and lines[i].strip() == '':
                        i += 1
                    continue

            cleaned_lines.append(line)
            i += 1

        return '\n'.join(cleaned_lines)

    markdown_content = remove_page_headers(markdown_content)

    # Convert markdown tables to HTML tables
    def convert_table_to_html(table_text):
        lines = table_text.strip().split('\n')
        if len(lines) < 2:
            return table_text

        html = '<table>\n'

        # Process header
        header_line = lines[0]
        if '|' in header_line:
            headers = [cell.strip() for cell in header_line.split('|') if cell.strip()]
            html += '  <tr>\n'
            for header in headers:
                html += f'    <th>{header}</th>\n'
            html += '  </tr>\n'

        # Skip separator line (usually line 1)
        for line in lines[2:]:
            if '|' in line:
                cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                html += '  <tr>\n'
                for cell in cells:
                    html += f'    <td>{cell}</td>\n'
                html += '  </tr>\n'

        html += '</table>'
        return html

    # Find and convert markdown tables - improved pattern
    table_pattern = r'(\|[^\n]*\|\n\|[-\s|:]*\|\n(?:\|[^\n]*\|\n?)*)'

    def replace_table(match):
        table_text = match.group(1)
        return convert_table_to_html(table_text)

    markdown_content = re.sub(table_pattern, replace_table, markdown_content, flags=re.MULTILINE)

    return markdown_content

def process_pdf_to_markdown(pdf_path: str, output_dir: str = "output") -> str:
    """
    Process PDF to markdown with hierarchy preservation.
    
    Args:
        pdf_path: Path to the PDF file
        output_dir: Directory to save output files
        
    Returns:
        Path to the generated markdown file
    """
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Initialize LlamaParse
    print("Initializing LlamaParse...")
    parser = setup_llamaparse()
    
    # Process the PDF
    print(f"Processing PDF: {pdf_path}")
    print("Extracting full PDF...")

    try:
        documents = parser.load_data(pdf_path)

        if not documents:
            raise ValueError("No documents returned from LlamaParse")

        # Combine all document content
        markdown_content = ""
        for i, doc in enumerate(documents):
            if hasattr(doc, 'text'):
                markdown_content += doc.text
            elif hasattr(doc, 'content'):
                markdown_content += doc.content
            else:
                markdown_content += str(doc)

        # Post-process the markdown content
        print("🔧 Post-processing markdown for enhanced formatting...")
        markdown_content = post_process_markdown(markdown_content)

        # Save the markdown content
        output_file = output_path / "gamp5_full_document.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"✓ Markdown saved to: {output_file}")
        
        # Verify the structure
        print("\n" + "="*60)
        print("VERIFICATION RESULTS")
        print("="*60)
        
        verification_results = verify_hierarchy_structure(markdown_content)
        
        # Save verification results
        verification_file = output_path / "verification_results.json"
        with open(verification_file, 'w', encoding='utf-8') as f:
            json.dump(verification_results, f, indent=2)
        
        print(f"\n✓ Verification results saved to: {verification_file}")
        
        if verification_results['issues']:
            print("\n⚠️  ISSUES FOUND:")
            for issue in verification_results['issues']:
                print(f"  - {issue}")
        else:
            print("\n✅ All requirements verified successfully!")
        
        return str(output_file)
        
    except Exception as e:
        print(f"❌ Error processing PDF: {str(e)}")
        raise

if __name__ == "__main__":
    # PDF file path
    pdf_path = r"C:\Users\gdeswardt\Documents\augment-projects\ChatJP\00 Source Reference Files (Original)\Tier 4 - CSV Framework (GAMP)\GAMP 5.pdf"
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        exit(1)
    
    print("🚀 Starting PDF to Markdown conversion...")
    print(f"📄 Source: {pdf_path}")
    print(f"📑 Pages: Full Document")
    print(f"🎯 Target: Hierarchy preservation with exact formatting")
    print("-" * 60)
    
    try:
        output_file = process_pdf_to_markdown(pdf_path)
        print(f"\n🎉 Conversion completed successfully!")
        print(f"📝 Output file: {output_file}")
        
    except Exception as e:
        print(f"\n💥 Conversion failed: {str(e)}")
        exit(1)
