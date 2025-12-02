# Quick Start Guide

## Prerequisites

- Python 3.11+
- OpenSearch 2.x (or use Docker Compose)
- Docker (optional, for containerized deployment)

## Local Development Setup

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   Create a `.env` file:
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

4. **Start OpenSearch (if not already running):**
   ```bash
   # Using Docker
   docker run -d -p 9200:9200 -p 9600:9600 \
     -e "discovery.type=single-node" \
     -e "plugins.security.disabled=true" \
     opensearchproject/opensearch:2.11.0
   ```

5. **Run the service:**
   ```bash
   python main.py
   ```

   The service will be available at `http://localhost:8000`

6. **Test the service:**
   ```bash
   # Health check
   curl http://localhost:8000/health
   
   # Or use the test script
   python test_example.py
   ```

## Docker Deployment

1. **Build the image:**
   ```bash
   docker build -t retriever-service .
   ```

2. **Run with Docker Compose (includes OpenSearch):**
   ```bash
   docker-compose -f docker-compose.example.yml up -d
   ```

## API Usage Examples

### Ingest Chunks (from chunking service)

```bash
curl -X POST "http://localhost:8000/chunks/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "projectid": "p_123",
    "fileid": "f_456",
    "file_version_id": "vf_789_3",
    "chunks": [
      {
        "chunk_ref": "c_00017",
        "text": "Sample chunk text...",
        "section_path": ["1. Intro", "Scope"],
        "object_type": "narrative",
        "page_range": [3, 4]
      }
    ]
  }'
```

### Query File-Specific Chunks

```bash
curl -X POST "http://localhost:8000/chunks/query/file/f_456?query=scope&projectid=p_123&max_results=5"
```

### Query Global Chunks (across all files)

```bash
curl -X POST "http://localhost:8000/chunks/query/global?query=methodology&projectid=p_123&max_results=10"
```

## Integration with Chunking Service

The chunking service should send POST requests to `/chunks/ingest` with the chunk data structure.

## Next Steps

- Configure OpenSearch authentication for production
- Set up monitoring and logging
- Configure CORS appropriately
- Add rate limiting if needed
- Set up reverse proxy (nginx) for production



