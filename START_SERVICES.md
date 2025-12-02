# How to Start Both Services

## Quick Start

### Terminal 1: Start Chunking Service
```bash
cd /home/sheetalsharma/DataRoom-ai-sheetal
docker-compose up -d
```

Wait for services to start (about 30 seconds), then verify:
```bash
curl http://localhost:8000/hello
```

### Terminal 2: Start Retriever Service
```bash
cd /home/himanshu-gcp/retriever_container
source venv/bin/activate
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8000
python main.py
```

Or use the script:
```bash
cd /home/himanshu-gcp/retriever_container
./run_retriever.sh
```

### Terminal 3: Test Both Services
```bash
cd /home/himanshu-gcp/retriever_container
./test_integration.sh
```

## Verify Services

**Chunking Service:**
- Health: `curl http://localhost:8000/health`
- Hello: `curl http://localhost:8000/hello`

**Retriever Service:**
- Health: `curl http://localhost:8001/health`
- Root: `curl http://localhost:8001/`
- Demo: Open http://localhost:8001/demo in browser
- Swagger: Open http://localhost:8001/docs in browser

## Ports

- **Chunking Service**: 8000
- **Retriever Service**: 8001
- **Chunking OpenSearch**: 9200
- **Retriever OpenSearch**: 9201 (if using separate instance)

## Troubleshooting

If services don't start:
1. Check if ports are already in use: `netstat -tlnp | grep -E "8000|8001"`
2. Check logs: `tail -f /tmp/retriever_service.log`
3. Check Docker: `docker ps` and `docker logs DataRoom-api`





