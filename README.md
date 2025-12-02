# RAG Retriever Service

A production-ready FastAPI service for ingesting and retrieving document chunks using OpenSearch. This service is part of a containerized RAG pipeline architecture.

## Features

- **Chunk Ingestion**: Receive and store chunks from the chunking service
- **File-Specific Queries**: Query chunks from a specific file (for file-specific chats)
- **Global Queries**: Query chunks across all files in a project (for unified chat)
- **OpenSearch Integration**: Efficient semantic search with proper indexing
- **Automatic Chunk Management**: Deactivates old chunks when new versions are ingested
- **Production Ready**: Health checks, error handling, logging, and Docker support

## Architecture

This service receives chunks from the chunking container and stores them in OpenSearch. When queries are made, it retrieves relevant chunks based on:
- Text similarity (semantic search)
- File filtering (for file-specific chats)
- Project filtering (for global chats)
- Additional filters (object type, page range, etc.)

## Setup

### Using Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your OpenSearch configuration

# Run the service
python main.py
```

### Using Docker

```bash
# Build the image
docker build -t retriever-service .

# Run the container
docker run -p 8000:8000 --env-file .env retriever-service
```

## Configuration

Create a `.env` file based on `.env.example`:

```env
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
OPENSEARCH_USE_SSL=False
OPENSEARCH_VERIFY_CERTS=False
OPENSEARCH_USERNAME=
OPENSEARCH_PASSWORD=
OPENSEARCH_INDEX_NAME=chunks_index
LOG_LEVEL=INFO
```

## API Endpoints

### Health Check
- `GET /health` - Check service and OpenSearch health

### Chunk Ingestion
- `POST /chunks/ingest` - Ingest chunks from chunking service
  ```json
  {
    "projectid": "p_123",
    "fileid": "f_456",
    "file_version_id": "vf_789_3",
    "chunks": [
      {
        "chunk_ref": "c_00017",
        "text": "chunk text...",
        "section_path": ["1. Intro", "Scope"],
        "object_type": "narrative",
        "page_range": [3, 4]
      }
    ]
  }
  ```

### Query Endpoints

#### File-Specific Query (for file-specific chat)
- `POST /chunks/query/file/{fileid}?query=your query&projectid=p_123`
  - Queries chunks from a specific file
  - Use this when user wants to chat about a single file

#### Global Query (for unified chat across all files)
- `POST /chunks/query/global?query=your query&projectid=p_123`
  - Queries chunks across all files in a project
  - Use this when user wants to chat about all files together

#### Generic Query
- `POST /chunks/query`
  ```json
  {
    "query": "your search query",
    "projectid": "p_123",
    "fileid": "f_456",  // Optional: omit for global search
    "max_results": 10,
    "filters": {
      "object_type": "narrative",
      "page_range": [1, 10]
    }
  }
  ```

### Management
- `DELETE /chunks/file/{fileid}?projectid=p_123` - Delete all chunks for a file
- `GET /chunks/stats?projectid=p_123&fileid=f_456` - Get chunk statistics

## Usage Examples

### Ingesting Chunks

```python
import requests

url = "http://localhost:8000/chunks/ingest"
data = {
    "projectid": "p_123",
    "fileid": "f_456",
    "file_version_id": "vf_789_3",
    "chunks": [
        {
            "chunk_ref": "c_00017",
            "text": "This is a sample chunk...",
            "section_path": ["1. Intro", "Scope"],
            "object_type": "narrative",
            "page_range": [3, 4]
        }
    ]
}
response = requests.post(url, json=data)
print(response.json())
```

### Querying File-Specific Chunks

```python
import requests

url = "http://localhost:8000/chunks/query/file/f_456"
params = {
    "query": "What is the scope?",
    "projectid": "p_123",
    "max_results": 5
}
response = requests.post(url, params=params)
print(response.json())
```

### Querying Global Chunks

```python
import requests

url = "http://localhost:8000/chunks/query/global"
params = {
    "query": "What are the main topics?",
    "projectid": "p_123",
    "max_results": 10
}
response = requests.post(url, params=params)
print(response.json())
```

## Integration with Other Services

This service is designed to work with:
1. **Chunking Service**: Receives chunks via `/chunks/ingest`
2. **LLM Service**: Receives query results to generate responses
3. **API Gateway**: Routes requests to appropriate endpoints

## Production Considerations

- Configure CORS appropriately in `main.py`
- Use environment variables for sensitive configuration
- Set up proper OpenSearch authentication
- Configure SSL/TLS for OpenSearch in production
- Set up monitoring and logging aggregation
- Use a reverse proxy (nginx) for production deployments
- Implement rate limiting if needed
- Add authentication/authorization middleware

## License

MIT



