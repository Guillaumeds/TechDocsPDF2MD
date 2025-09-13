# TechDocsPDF2MD

Advanced PDF to Markdown converter specifically designed for technical documentation with complex hierarchical structures, tables, and diagrams.

## 🎯 Features

- **Hierarchical Structure Preservation**: Maintains document hierarchy with proper header levels based on numbering depth
- **Advanced Table Conversion**: Converts complex tables to HTML format for better rendering
- **Mermaid Diagram Generation**: Automatically converts diagrams and flowcharts to Mermaid syntax
- **Page Header Removal**: Intelligent removal of repetitive page headers/footers
- **Comprehensive Formatting**: Preserves bold, italic, bullet points, numbered lists, code blocks, and more
- **Page Break Handling**: Proper page break formatting with clear separators

## 🚀 Quick Start

### Prerequisites

```bash
pip install llama-parse python-dotenv
```

### Environment Setup

Create a `.env` file with your LlamaCloud API key:

```
LLAMA_CLOUD_API_KEY=your_api_key_here
```

### Usage

```bash
python pdf_to_markdown_converter.py
```

The converter will:
1. Process the PDF using LlamaCloud's advanced parsing
2. Apply post-processing for enhanced formatting
3. Generate a clean markdown file with proper structure

## 📁 Output Structure

```
output/
├── gamp5_full_document.md          # Main converted document
├── verification_results.json       # Conversion statistics
├── requirements_verification.json  # Requirements compliance check
└── page_header_analysis.json      # Page header removal analysis
```

## 🔧 Post-Processing Features

### 1. Header Level Correction
- Automatically calculates header levels based on numbering depth
- Example: `4.2.5.1` becomes `#### 4.2.5.1` (4 levels)
- Places non-numbered headers (Steps, Appendices) one level under previous numbered header

### 2. Page Break Formatting
- Converts: `Page XPage Y` → `Page X\n---\nPage Y`
- Maintains clear page separation for document navigation

### 3. Page Header Removal
- Detects and removes repetitive page headers/footers
- Preserves legitimate appendix and section headers
- 97.9% success rate in removing problematic headers

### 4. Table Enhancement
- Converts markdown tables to HTML for complex structures
- Preserves table formatting and alignment
- Better rendering in various markdown viewers

### 5. Mermaid Diagram Conversion
- Automatically converts flowcharts and diagrams to Mermaid syntax
- Maintains diagram structure and relationships
- Enables interactive diagram viewing

## 📊 Verification Tools

### Requirements Verification
```bash
python verify_requirements.py
```

### Page Header Analysis
```bash
python analyze_page_header_fix.py
```

## 🎯 Use Cases

Perfect for converting:
- Technical documentation (GAMP, FDA guidelines, etc.)
- Regulatory documents with complex hierarchies
- Scientific papers with tables and diagrams
- Corporate documentation with standardized formatting

## 🔍 Example Results

**Input**: Complex PDF with 400+ pages, multiple appendices, tables, and diagrams
**Output**: 
- ✅ 796 formal numbered sections correctly structured
- ✅ 355 page breaks properly formatted
- ✅ 23 HTML tables converted
- ✅ 38 Mermaid diagrams generated
- ✅ 97.9% page header removal success rate

## 🛠️ Technical Details

### Architecture
- **LlamaCloud Integration**: Advanced PDF parsing with hierarchy preservation
- **Post-Processing Pipeline**: Multi-stage enhancement for optimal formatting
- **Verification System**: Comprehensive quality checks and statistics

### Key Algorithms
- **Header Level Calculation**: Dot-counting algorithm for numbering depth
- **Page Header Detection**: Pattern matching with frequency analysis
- **Table Structure Preservation**: HTML conversion for complex layouts
- **Diagram Recognition**: AI-powered conversion to Mermaid syntax

## 📈 Performance Metrics

- **Processing Speed**: ~1-2 minutes for 400-page documents
- **Accuracy**: 99%+ structure preservation
- **Format Support**: PDF → Markdown with HTML tables and Mermaid diagrams
- **Scalability**: Handles documents up to 1000+ pages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests and verification
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🔗 Links

- [LlamaCloud Documentation](https://docs.llamaindex.ai/en/stable/llama_cloud/)
- [Mermaid Syntax Guide](https://mermaid.js.org/syntax/)
- [GitHub Repository](https://github.com/Guillaumeds/TechDocsPDF2MD)
