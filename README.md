# Local LLM Policy Gap Analyzer - Modular Architecture

Offline cybersecurity policy gap analysis tool with OCR support, modular design, and human-in-the-loop review.

## Architecture

The application follows a strict layered architecture:

```
┌─────────────────────────────────────┐
│   1. Streamlit UI Layer             │
│   - app.py (main entry)             │
│   - ui/sidebar_config.py            │
│   - ui/results_view.py              │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   2. Application Logic Layer        │
│   - core/orchestrator.py            │
│   - core/chunker.py                 │
│   - core/aggregator.py              │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   3. Analysis Engine                │
│   - engine/analyzer.py              │
│   - engine/keyword_filter.py        │
│   - engine/prompt_builder.py        │
│   - engine/response_parser.py       │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   4. LLM Interface Layer            │
│   - llm/model_loader.py             │
│   - llm/llm_runner.py               │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   5. Data Layer                     │
│   - data/extractors.py (OCR)        │
│   - data/checklist_loader.py        │
│   - data/report_builder.py          │
│   - utils/temp_manager.py           │
│   - utils/file_hash.py              │
└─────────────────────────────────────┘
```

## Features

### Core Capabilities
- **Fully Offline**: No external API calls
- **OCR Support**: Extracts text from scanned PDFs and images
- **Multi-Format**: TXT, PDF, DOCX, PNG, JPG
- **Modular Design**: Clean separation of concerns
- **Temp Workspace**: Per-assessment isolated folders
- **Human Review**: Edit and approve AI suggestions

### Compliance Frameworks
- **Document-Driven**: Upload any compliance framework document
- Auto-detects controls from NIST CSF, ISO 27001, CIS, and more
- Automatic keyword generation
- Cached parsing for performance

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Tesseract OCR (for OCR support)

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download installer from: https://github.com/UB-Mannheim/tesseract/wiki

### 3. Download LLM Model

Download a quantized GGUF model:

```bash
mkdir -p model
```

**Recommended models:**
- Llama 2 7B Chat Q4: https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF
- Mistral 7B Instruct Q4: https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF

Place the downloaded `.gguf` file in `./model/model.gguf`

## Usage

### 1. Start the Application

```bash
streamlit run app.py
```

### 2. Configure Settings

In the sidebar:
- **Model Path**: Verify path to your GGUF model
- **Checklist**: Select compliance framework
- **OCR**: Enable for scanned documents
- **Chunking**: Adjust chunk size and overlap
- **Human Review**: Enable to review AI suggestions

### 3. Upload Policy Document

- Click "Choose a policy document"
- Upload TXT, PDF, DOCX, or image file
- Click "Run Analysis"

### 4. Review Results

- View coverage summary and metrics
- Examine missing controls
- Review AI-generated suggestions
- Edit and approve suggestions (if enabled)
- Download reports (TXT or JSON)

## Project Structure

```
.
├── app.py                      # Main entry point
├── requirements.txt            # Dependencies
├── README.md                   # This file
│
├── ui/                         # UI Layer
│   ├── sidebar_config.py       # Sidebar configuration
│   └── results_view.py         # Results display
│
├── core/                       # Application Logic
│   ├── orchestrator.py         # Main workflow orchestration
│   ├── chunker.py              # Text chunking with overlap
│   └── aggregator.py           # Result aggregation
│
├── engine/                     # Analysis Engine
│   ├── analyzer.py             # Control analysis
│   ├── keyword_filter.py       # Pre-filtering
│   ├── prompt_builder.py       # Prompt construction
│   └── response_parser.py      # JSON parsing
│
├── llm/                        # LLM Interface
│   ├── model_loader.py         # Model loading & caching
│   └── llm_runner.py           # Inference execution
│
├── data/                       # Data Layer
│   ├── extractors.py           # Text extraction + OCR
│   ├── checklist_loader.py     # Checklist loading
│   └── report_builder.py       # Report generation
│
├── utils/                      # Utilities
│   ├── temp_manager.py         # Temp folder management
│   └── file_hash.py            # File hashing
│
├── checklist_docs/             # Compliance Framework Documents
│   ├── sample_nist_csf.txt     # Sample NIST CSF checklist
│   └── (your documents here)   # PDF/DOCX/TXT checklists
│
├── temp_runs/                  # Per-assessment workspaces
│   └── YYYYMMDD_HHMMSS_hash/
│       ├── extracted_text.txt
│       ├── chunks.json
│       ├── llm_raw_outputs.json
│       └── final_report.json
│
└── sample_policy.txt           # Sample policy document
```

## Custom Checklists

### Document-Driven Approach

Place checklist documents in `checklist_docs/` folder or upload directly:

**Supported Formats**: PDF, DOCX, TXT

**Example Format**:
```
ID.AM-1: Asset Management - Physical Devices
Policy must define processes for identifying and managing physical 
devices and systems. Include asset inventory procedures.

ID.AM-2: Asset Management - Software Platforms
Policy must define processes for identifying and managing software 
platforms and applications.
```

**Automatic Features**:
- Control ID detection (NIST, ISO, CIS patterns)
- Keyword extraction from text
- Caching for fast reuse
- OCR support for scanned documents

## Temp Workspace

Each analysis creates a timestamped folder in `temp_runs/`:

- `extracted_text.txt`: Raw extracted text
- `chunks.json`: Document chunks with metadata
- `llm_raw_outputs.json`: Raw LLM responses per control
- `final_report.json`: Complete analysis results

Old runs are automatically cleaned up (configurable in sidebar).

## Configuration

### Model Settings
- Temperature: 0.2 (deterministic)
- Max tokens: 300
- Context length: 2048

### Chunking
- Default chunk size: 1500 characters
- Default overlap: 200 characters
- Adjustable via sidebar

### OCR
- Auto-triggers when PDF has <50 characters
- Threshold configurable in sidebar
- Supports PNG, JPG, JPEG images

## Troubleshooting

**Model not found:**
- Verify model path in sidebar
- Ensure GGUF file exists
- Check file permissions

**OCR not working:**
- Install Tesseract OCR
- Verify `tesseract` command works in terminal
- Check image quality

**Out of memory:**
- Use smaller quantized model (Q4 instead of Q8)
- Reduce chunk size
- Close other applications

**Slow analysis:**
- Normal for CPU inference (2-5 min per control)
- Consider smaller model
- GPU acceleration requires llama-cpp-python with CUDA

## License

MIT License
