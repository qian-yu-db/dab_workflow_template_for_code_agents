# Document Processing Pipeline

A Databricks Asset Bundle (DAB) for processing unstructured documents using AI document parsing.

## Workflow Diagram

![Workflow Diagram](docs/workflow-diagram.png)

## Project Structure

```
.
├── databricks.yml                              # Main bundle configuration
├── resources/
│   └── document_processing_pipeline.job.yml   # Job definition with tasks
├── notebooks/
│   ├── 00-clean-pipeline-tables.py            # Cleanup utility
│   ├── 01_parse_documents.py                  # Document parsing with ai_parse_document
│   └── 02_extract_document_content.py         # Content extraction from parsed documents
├── tests/
│   ├── conftest.py                            # Shared pytest fixtures
│   ├── test_00_clean_pipeline_tables.py       # Tests for cleanup notebook
│   ├── test_01_parse_documents.py             # Tests for parsing notebook
│   └── test_02_extract_document_content.py    # Tests for extraction notebook
├── docs/
│   └── workflow-diagram.mermaid               # Workflow diagram source
├── run_workflow.sh                            # Deployment and execution script
├── pyproject.toml                             # Python project configuration
└── README.md                                  # This file
```

## Pipeline Tasks

### 1. Clean Pipeline Tables (00-clean-pipeline-tables.py)

Utility notebook to clean up pipeline tables and checkpoints. Set `clean_pipeline_tables=Yes` to perform cleanup.

**Parameters:**
- `catalog`: Unity Catalog name (default: `fins_genai`)
- `schema`: Schema name (default: `unstructured_documents`)
- `clean_pipeline_tables`: Whether to clean tables (`Yes`/`No`)

### 2. Parse Documents (01_parse_documents.py)

Parses PDF and image files using `ai_parse_document` function (version 2.0).

**Parameters:**
- `catalog`: Unity Catalog name
- `schema`: Schema name
- `source_volume_path`: Path to input documents
- `output_volume_path`: Path for extracted images

**Output:** `parsed_documents_raw` Delta table

### 3. Extract Document Content (02_extract_document_content.py)

Extracts clean text content from parsed documents, including figure descriptions.

**Parameters:**
- `catalog`: Unity Catalog name
- `schema`: Schema name
- `source_table_name`: Source table (default: `parsed_documents_raw`)

**Output:** `parsed_documents_content` Delta table

## Usage

### Prerequisites

- Databricks CLI configured with DEFAULT profile
- Access to Unity Catalog with appropriate permissions
- Source documents uploaded to the input volume

### 1. Validate Bundle

```bash
databricks bundle validate --profile DEFAULT -t dev
```

### 2. Deploy Bundle

```bash
databricks bundle deploy --profile DEFAULT -t dev
```

### 3. Run Workflow

```bash
# Using the helper script
./run_workflow.sh --profile DEFAULT --target dev

# Or directly with Databricks CLI
databricks bundle run --profile DEFAULT document_processing_pipeline_job -t dev
```

### 4. Run with Variable Overrides

```bash
./run_workflow.sh --profile DEFAULT --target dev \
  --var catalog=my_catalog \
  --var schema=my_schema
```

### 5. Deploy to Production

```bash
databricks bundle deploy --profile DEFAULT -t prod
./run_workflow.sh --profile DEFAULT --target prod
```

## Development

### Running Tests

```bash
# Install dev dependencies
uv sync --group dev

# Run tests
uv run pytest tests/ -v

# Run tests with coverage
uv run pytest tests/ --cov=notebooks --cov-report=term-missing
```

### Formatting Code

```bash
# Format notebooks with black
uv run black notebooks/

# Sort imports
uv run isort tests/

# Format test files
uv run black tests/

# Lint with ruff
uv run ruff check --fix notebooks/ tests/
```

## Configuration

### Variables

The bundle supports the following variables (defined in `databricks.yml`):

| Variable | Description | Default |
|----------|-------------|---------|
| `catalog` | Unity Catalog name | `fins_genai` |
| `schema` | Schema name | `unstructured_documents` |
| `source_volume_path` | Input documents path | `/Volumes/.../inputs/` |
| `output_volume_path` | Output path | `/Volumes/.../outputs/` |
| `checkpoint_base_path` | Checkpoint location | `checkpoints/ai_parse_document_workflow` |
| `clean_pipeline_tables` | Cleanup flag | `No` |

### Targets

- **dev**: Development mode (default)
- **prod**: Production mode

## Test Coverage

The project includes 32 unit tests covering:
- Widget parameter handling
- Spark SQL operations (mocked)
- File operations for cleanup
- Delta table read/write configuration
- Content extraction logic
- Error handling

## License

Internal use only.
