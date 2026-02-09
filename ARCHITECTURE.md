# Architecture Documentation

## Overview

The Local LLM Policy Gap Analyzer follows a strict 5-layer architecture with clear separation of concerns. Each layer has specific responsibilities and communicates only with adjacent layers.

## Layer Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    1. UI LAYER                              │
│  Streamlit interface, user interactions, display logic      │
│                                                             │
│  Files:                                                     │
│  - app.py (main entry point)                               │
│  - ui/sidebar_config.py (configuration UI)                 │
│  - ui/results_view.py (results display)                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ User actions, config
                       ↓
┌─────────────────────────────────────────────────────────────┐
│              2. APPLICATION LOGIC LAYER                     │
│  Workflow orchestration, data transformation                │
│                                                             │
│  Files:                                                     │
│  - core/orchestrator.py (main workflow)                    │
│  - core/chunker.py (text chunking)                         │
│  - core/aggregator.py (result aggregation)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Chunks, controls
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                3. ANALYSIS ENGINE                           │
│  Control analysis, filtering, prompt/response handling      │
│                                                             │
│  Files:                                                     │
│  - engine/analyzer.py (control analysis)                   │
│  - engine/keyword_filter.py (pre-filtering)                │
│  - engine/prompt_builder.py (prompt construction)          │
│  - engine/response_parser.py (JSON parsing)                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Prompts
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                4. LLM INTERFACE LAYER                       │
│  Model loading, inference execution, caching                │
│                                                             │
│  Files:                                                     │
│  - llm/model_loader.py (model loading & caching)           │
│  - llm/llm_runner.py (inference execution)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Model responses
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                    5. DATA LAYER                            │
│  File I/O, extraction, persistence, utilities               │
│                                                             │
│  Files:                                                     │
│  - data/extractors.py (text extraction + OCR)              │
│  - data/checklist_loader.py (checklist loading)            │
│  - data/report_builder.py (report generation)              │
│  - utils/temp_manager.py (temp folder management)          │
│  - utils/file_hash.py (file hashing)                       │
└─────────────────────────────────────────────────────────────┘
```

## Layer Responsibilities

### 1. UI Layer
**Purpose**: User interface and interaction

**Responsibilities**:
- Render Streamlit components
- Collect user input and configuration
- Display analysis results
- Handle file uploads
- Provide download functionality

**Key Components**:
- `app.py`: Main entry point, orchestrates UI flow
- `sidebar_config.py`: Configuration sidebar with all settings
- `results_view.py`: Results dashboard with metrics, tables, and review interface

**Dependencies**: Application Logic Layer (orchestrator)

---

### 2. Application Logic Layer
**Purpose**: Business logic and workflow orchestration

**Responsibilities**:
- Coordinate analysis workflow
- Manage data flow between layers
- Transform and prepare data
- Aggregate results from multiple sources

**Key Components**:
- `orchestrator.py`: Main workflow coordinator
  - Loads model and checklist
  - Extracts and chunks text
  - Triggers analysis
  - Saves results to temp folder
- `chunker.py`: Text chunking with overlap
- `aggregator.py`: Combines chunk-level results into control-level results

**Dependencies**: Analysis Engine, Data Layer

---

### 3. Analysis Engine
**Purpose**: Core analysis logic

**Responsibilities**:
- Analyze controls against policy text
- Filter chunks by keywords
- Build structured prompts
- Parse LLM responses
- Determine coverage levels

**Key Components**:
- `analyzer.py`: Main analysis orchestration
  - Iterates through controls
  - Coordinates keyword filtering
  - Manages prompt/response cycle
- `keyword_filter.py`: Fast pre-filtering before LLM
- `prompt_builder.py`: Constructs structured prompts
- `response_parser.py`: Extracts JSON from LLM responses

**Dependencies**: LLM Interface Layer

---

### 4. LLM Interface Layer
**Purpose**: LLM model management and inference

**Responsibilities**:
- Load and cache GGUF models
- Execute inference
- Handle model errors
- Manage model lifecycle

**Key Components**:
- `model_loader.py`: Loads models with Streamlit caching
  - Uses ctransformers
  - Configures temperature, tokens, context
- `llm_runner.py`: Executes inference with error handling

**Dependencies**: None (lowest level for LLM)

---

### 5. Data Layer
**Purpose**: Data persistence and I/O operations

**Responsibilities**:
- Extract text from various formats
- OCR for scanned documents
- Load compliance checklists
- Generate reports
- Manage temp folders
- Compute file hashes

**Key Components**:
- `extractors.py`: Multi-format text extraction
  - TXT, PDF, DOCX support
  - OCR fallback for scanned PDFs
  - Image OCR (PNG, JPG)
- `checklist_loader.py`: JSON checklist loading and validation
- `report_builder.py`: Generate TXT and JSON reports
- `temp_manager.py`: Create and cleanup temp folders
- `file_hash.py`: Compute file hashes for unique IDs

**Dependencies**: None (lowest level for data)

---

## Data Flow

### Analysis Workflow

```
1. User uploads file
   ↓
2. UI Layer → Application Logic Layer
   - Pass file and config
   ↓
3. Orchestrator coordinates:
   a. Load model (LLM Interface)
   b. Load checklist (Data Layer)
   c. Extract text (Data Layer)
   d. Chunk text (Application Logic)
   ↓
4. For each control:
   a. Filter chunks (Analysis Engine)
   b. Build prompts (Analysis Engine)
   c. Run inference (LLM Interface)
   d. Parse responses (Analysis Engine)
   ↓
5. Aggregate results (Application Logic)
   ↓
6. Display results (UI Layer)
   ↓
7. Generate reports (Data Layer)
```

### Temp Folder Structure

Each analysis creates a timestamped folder:

```
temp_runs/
└── 20240209_143022_a1b2c3d4/
    ├── extracted_text.txt      # Raw extracted text
    ├── chunks.json             # Document chunks with metadata
    ├── llm_raw_outputs.json    # Raw LLM responses per control
    └── final_report.json       # Complete analysis results
```

## Design Principles

### 1. Separation of Concerns
Each layer has a single, well-defined responsibility. No layer performs tasks outside its scope.

### 2. Dependency Direction
Dependencies flow downward only. Upper layers depend on lower layers, never the reverse.

### 3. Modularity
Each module can be tested, modified, or replaced independently without affecting other layers.

### 4. Caching Strategy
- Model loading cached at LLM Interface Layer
- No caching in other layers to ensure fresh data

### 5. Error Handling
Each layer handles its own errors and propagates meaningful messages upward.

## Extension Points

### Adding New Document Formats
Extend `data/extractors.py`:
```python
def extract_text_new_format(uploaded_file) -> str:
    # Implementation
    pass
```

### Adding New Compliance Frameworks
Create JSON file in `checklists/`:
```json
{
  "framework": "New Framework",
  "controls": [...]
}
```

### Custom Prompt Templates
Extend `engine/prompt_builder.py`:
```python
def build_custom_prompt(template, variables):
    # Implementation
    pass
```

### Alternative LLM Backends
Replace `llm/model_loader.py` and `llm/llm_runner.py` while maintaining the same interface.

## Testing Strategy

### Unit Tests
- Test each module independently
- Mock dependencies from lower layers
- Focus on single responsibility

### Integration Tests
- Test layer interactions
- Verify data flow between layers
- Test error propagation

### End-to-End Tests
- Test complete workflow
- Use sample documents and checklists
- Verify output correctness

## Performance Considerations

### Bottlenecks
1. **LLM Inference**: Slowest operation (2-5 min per control on CPU)
2. **OCR Processing**: Slow for large scanned PDFs
3. **File I/O**: Minimal impact

### Optimization Strategies
1. **Model Caching**: Load once, reuse across analyses
2. **Keyword Pre-filtering**: Skip irrelevant chunks
3. **Chunk Overlap**: Balance context vs redundancy
4. **Temp Folder Cleanup**: Prevent disk space issues

## Security Considerations

1. **Offline Operation**: No data leaves local machine
2. **Temp Folder Isolation**: Each analysis in separate folder
3. **File Hash Verification**: Detect file tampering
4. **Input Validation**: Validate checklists and configs
5. **Error Messages**: Don't expose sensitive paths

## Future Enhancements

1. **Parallel Processing**: Analyze multiple controls concurrently
2. **GPU Support**: Faster inference with CUDA
3. **Batch Processing**: Analyze multiple documents
4. **Custom Models**: Support for different model architectures
5. **Export Formats**: PDF, HTML, Markdown reports
6. **Comparison Mode**: Compare multiple policy versions
