# Integration Guide: Chunking Service + Retriever Service

This guide explains how to connect the chunking service (DataRoom-ai-sheetal) with the retriever service.

## Architecture

```
Chunking Service (Port 8000)
    ↓ (creates chunks in JSONL)
    ↓ (webhook/call to retriever)
Retriever Service (Port 8001)
    ↓ (ingests chunks)
OpenSearch (Port 9201)
    ↓ (stores chunks)
Agent (decides retrieval strategy)
    ↓ (retrieves chunks)
User Query Results
```

## Port Configuration

To avoid conflicts, services run on different ports:

- **Chunking Service**: Port 8000
- **Retriever Service**: Port 8001
- **Chunking OpenSearch**: Port 9200
- **Retriever OpenSearch**: Port 9201
- **MongoDB**: Port 27017
- **Dashboards**: Port 5601

## Integration Methods

### Method 1: Webhook (Recommended)

The chunking service calls the retriever webhook when chunks are ready.

**Endpoint**: `POST /chunks/webhook/chunking`

**Request Body**:
```json
{
  "project_id": "p_123",
  "file_id": "f_456",
  "file_version_id": "v_f_456_1",
  "chunk_uri": "/app/uploads/projects/p_123/derived/f_456/1/all_chunks.jsonl",
  "status": "parsed"
}
```

**Setup in Chunking Service**:
After chunking completes, add a webhook call:
```python
# In chunking service, after chunks are created
import httpx

async def notify_retriever(project_id, file_id, file_version_id, chunk_uri):
    async with httpx.AsyncClient() as client:
        await client.post(
            "http://retriever:8001/chunks/webhook/chunking",
            json={
                "project_id": project_id,
                "file_id": file_id,
                "file_version_id": file_version_id,
                "chunk_uri": chunk_uri,
                "status": "parsed"
            }
        )
```

### Method 2: Manual Sync

Manually trigger sync from retriever service.

**Endpoint**: `POST /chunks/sync/{project_id}/{file_id}`

**Example**:
```bash
curl -X POST "http://localhost:8001/chunks/sync/p_123/f_456"
```

This will:
1. Fetch chunk info from chunking service
2. Load chunks from JSONL file
3. Ingest into retriever's OpenSearch

### Method 3: Polling (Future)

Can be implemented to periodically check for new chunks.

## Running Both Services

### Option 1: Using Integrated Docker Compose

```bash
cd /home/himanshu-gcp/retriever_container
docker-compose -f docker-compose.integrated.yml up -d
```

This starts:
- Retriever service on port 8001
- Chunking service on port 8000
- Both OpenSearch instances
- MongoDB
- Dashboards

### Option 2: Run Separately

**Start Chunking Service**:
```bash
cd /home/sheetalsharma/DataRoom-ai-sheetal
docker-compose up -d
```

**Start Retriever Service**:
```bash
cd /home/himanshu-gcp/retriever_container
# Update .env with PORT=8001
python main.py
```

## Environment Variables

### Retriever Service (.env)
```env
PORT=8001
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9201
CHUNKING_SERVICE_URL=http://localhost:8000
AGENT_ENABLED=true
AGENT_MODEL_PATH=./models/qwen2.5-3b-instruct-q4_k_m.gguf
```

### Chunking Service
Keep existing configuration, but ensure it can reach retriever at `http://retriever:8001` (in Docker) or `http://localhost:8001` (local).

## Workflow

1. **User uploads file** → Chunking service (port 8000)
2. **File is parsed** → Chunking service creates chunks
3. **Chunks saved** → JSONL file created at `chunk_uri`
4. **Webhook called** → Retriever service (port 8001) receives notification
5. **Chunks ingested** → Retriever loads JSONL and ingests into OpenSearch
6. **User queries** → Retriever uses agent to decide strategy and retrieves chunks

## Testing Integration

1. **Upload a file to chunking service**:
```bash
curl -X POST "http://localhost:8000/projects/p_123/files" \
  -F "files=@document.pdf"
```

2. **Parse the file**:
```bash
curl -X POST "http://localhost:8000/projects/p_123/files/f_456/parse_latest"
```

3. **Manually sync to retriever** (if webhook not set up):
```bash
curl -X POST "http://localhost:8001/chunks/sync/p_123/f_456"
```

4. **Query retriever**:
```bash
curl -X POST "http://localhost:8001/chunks/query/agent?query=test&projectid=p_123"
```

## Troubleshooting

**Port conflicts**:
- Ensure chunking service uses 8000
- Ensure retriever service uses 8001
- Check with `netstat -tlnp | grep -E "8000|8001"`

**Chunks not syncing**:
- Check chunk_uri path is accessible
- Verify JSONL file exists and is readable
- Check retriever logs: `tail -f /tmp/retriever_service.log`

**Network connectivity**:
- In Docker: Use service names (e.g., `http://retriever:8001`)
- Locally: Use `localhost` or `127.0.0.1`

## Next Steps

1. Modify chunking service to call webhook after chunking completes
2. Test end-to-end flow
3. Set up monitoring/alerting for failed syncs
4. Consider adding retry logic for failed ingestions

