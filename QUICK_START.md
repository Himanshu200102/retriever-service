# Quick Start Guide - Running Both Services

## Step 1: Start Chunking Service

Open Terminal 1:
```bash
cd /home/sheetalsharma/DataRoom-ai-sheetal
docker-compose up -d
```

Wait 30 seconds, then verify:
```bash
curl http://localhost:8000/hello
# Should return: {"message":"hello from dataroom api","env":"..."}
```

## Step 2: Start Retriever Service

Open Terminal 2:
```bash
cd /home/himanshu-gcp/retriever_container
source venv/bin/activate
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8000
python main.py
```

You should see:
```
INFO:     Started server process [...]
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

## Step 3: Verify Both Services

Open Terminal 3:
```bash
# Test chunking service
curl http://localhost:8000/health

# Test retriever service  
curl http://localhost:8001/health

# Test retriever root
curl http://localhost:8001/
```

## Step 4: Access in Browser

- **Chunking Service Docs**: http://localhost:8000/docs
- **Retriever Service Demo**: http://localhost:8001/demo
- **Retriever Service Docs**: http://localhost:8001/docs

## Testing Integration

### Test 1: Manual Sync
```bash
# After uploading and parsing a file in chunking service
curl -X POST "http://localhost:8001/chunks/sync/{project_id}/{file_id}"
```

### Test 2: Webhook (if configured)
The chunking service should call:
```bash
POST http://localhost:8001/chunks/webhook/chunking
{
  "project_id": "...",
  "file_id": "...",
  "file_version_id": "...",
  "chunk_uri": "/path/to/chunks.jsonl",
  "status": "parsed"
}
```

### Test 3: Query with Agent
```bash
curl -X POST "http://localhost:8001/chunks/query/agent?query=test&projectid=YOUR_PROJECT_ID"
```

## Troubleshooting

**Port already in use:**
```bash
# Check what's using the ports
lsof -i :8000
lsof -i :8001

# Kill processes if needed
kill -9 <PID>
```

**Services not starting:**
- Check logs: `tail -f /tmp/retriever_service.log`
- Check Docker: `docker logs DataRoom-api`
- Verify OpenSearch is running: `curl http://localhost:9200`

**Import errors:**
```bash
cd /home/himanshu-gcp/retriever_container
source venv/bin/activate
pip install -r requirements.txt
```





