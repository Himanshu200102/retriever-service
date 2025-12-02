# Agent Setup Guide

The retriever service includes an intelligent agent that automatically decides between file-specific and global retrieval strategies using a local GGUF model (no API calls, fully secure).

## Features

- **Intelligent Routing**: Agent analyzes queries to decide retrieval strategy
- **Fully Local**: Uses GGUF models, no external API calls
- **Secure**: All processing happens locally
- **Fallback**: Rule-based decision making if model not available

## Model Recommendations

For decision-making tasks, we recommend small, efficient models:

1. **Qwen 2.5 3B** (Recommended) - Excellent reasoning, 2.4GB
2. **Llama 3.2 3B** - Good balance, 2.4GB  
3. **Phi-3 Mini** - Fast and efficient, 2.4GB

## Setup

### Option 1: Download Model Automatically

```bash
cd retriever_container
python download_model.py qwen2.5-3b
```

This will download the model to `models/` directory.

### Option 2: Manual Download

1. Download a GGUF model from HuggingFace
2. Place it in the `models/` directory
3. Update `.env` file with the path

### Configuration

Add to your `.env` file:

```env
# Agent Configuration
AGENT_ENABLED=true
AGENT_MODEL_PATH=/path/to/your/model.gguf
```

Or set the path relative to the project:

```env
AGENT_MODEL_PATH=./models/qwen2.5-3b-instruct-q4_k_m.gguf
```

## Usage

### Agent Query Endpoint

```bash
POST /chunks/query/agent
```

**Parameters:**
- `query` (required): The search query
- `projectid` (required): Project identifier
- `available_fileids` (optional): List of file IDs to consider
- `max_results_per_file` (optional, default: 10): Max chunks per file for file-specific
- `max_results_global` (optional, default: 10): Max chunks for global retrieval

**Example:**

```bash
curl -X POST "http://localhost:8000/chunks/query/agent" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the key services in each file?",
    "projectid": "cre_project_001",
    "max_results_per_file": 5
  }'
```

**Response:**

```json
{
  "strategy": "file_specific",
  "reasoning": "Query asks about information in each file separately",
  "query": "What are the key services in each file?",
  "projectid": "cre_project_001",
  "results": {
    "file1": [/* chunks */],
    "file2": [/* chunks */]
  }
}
```

## Decision Logic

### File-Specific Retrieval

The agent chooses file-specific when the query:
- Mentions "each file", "per file", "for each file"
- Asks for comparisons between files
- References specific files
- Asks "which file" or "what file"

### Global Retrieval

The agent chooses global when the query:
- Asks for general information
- Uses "all files", "across all", "overall"
- Asks for aggregated or combined information
- Doesn't specify a particular file

## Fallback Mode

If no model is configured or model loading fails, the agent uses rule-based decision making with keyword matching. This ensures the service always works, even without a model.

## Performance

- **With Model**: ~100-500ms decision time (depending on hardware)
- **Without Model**: <10ms (rule-based fallback)

## Troubleshooting

**Model not loading:**
- Check file path is correct
- Ensure model file exists and is readable
- Check logs for specific error messages

**Slow performance:**
- Use a smaller quantized model (Q4_K_M or Q4_0)
- Reduce context window if needed
- Consider using CPU with more threads

**Agent disabled:**
- Check `AGENT_ENABLED=true` in `.env`
- Service will return 503 if agent is disabled but endpoint is called

## Example Queries

**File-Specific:**
- "What are the key services in each file?"
- "Compare the market data across different files"
- "Which file contains information about property management?"

**Global:**
- "What are the main topics across all files?"
- "Summarize the key points from all documents"
- "What is the overall market trend?"

