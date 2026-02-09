# Quick Start Guide

Get the Local LLM Policy Gap Analyzer running in 5 minutes.

## Prerequisites

- Python 3.8+
- pip package manager
- Tesseract OCR (optional, for scanned documents)

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Download a Model

Download a GGUF model file (4-5 GB):

```bash
# Create model directory
mkdir -p model

# Option A: Download Llama 2 7B Chat (recommended)
# Visit: https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF
# Download: llama-2-7b-chat.Q4_K_M.gguf
# Place in: ./model/model.gguf

# Option B: Use wget (if available)
wget -O model/model.gguf https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF/resolve/main/llama-2-7b-chat.Q4_K_M.gguf
```

## Step 3: Run the App

```bash
streamlit run app.py
```

The app opens at: http://localhost:8501

## Step 4: Analyze a Policy

1. **Select Framework**: Choose NIST CSF, ISO 27001, or Custom in sidebar
2. **Upload Document**: Click "Choose a policy document"
3. **Run Analysis**: Click "Run Analysis" button
4. **Review Results**: View coverage, gaps, and suggestions
5. **Download Report**: Export as TXT or JSON

## Test with Sample Policy

Use the included `sample_policy.txt` to test the system:

1. Upload `sample_policy.txt`
2. Select "NIST CSF" framework
3. Run analysis
4. Expect ~60-70% coverage with some gaps

## Optional: Install OCR Support

For scanned PDFs and images:

**macOS:**
```bash
brew install tesseract
```

**Ubuntu:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Troubleshooting

**"Model not found" error:**
- Verify `./model/model.gguf` exists
- Check file size (should be 3-5 GB)
- Update path in sidebar if different location

**Slow analysis:**
- Normal for CPU (2-5 minutes per control)
- First run loads model (cached after)
- Consider smaller Q4 model vs Q8

**Import errors:**
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (need 3.8+)

## Next Steps

- Create custom checklists in `checklists/` folder
- Enable human review in sidebar
- Adjust chunk size for better accuracy
- Review temp files in `temp_runs/` folder

## Architecture Overview

```
UI Layer (Streamlit)
    ↓
Application Logic (Orchestrator, Chunker, Aggregator)
    ↓
Analysis Engine (Analyzer, Keyword Filter, Prompt Builder)
    ↓
LLM Interface (Model Loader, LLM Runner)
    ↓
Data Layer (Extractors, Checklist Loader, Report Builder)
```

## Support

For issues or questions:
1. Check README.md for detailed documentation
2. Review temp_runs/ folder for debug info
3. Verify model and checklist paths in sidebar
