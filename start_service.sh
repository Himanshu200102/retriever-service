#!/bin/bash
# Start retriever service on port 8001
cd /home/himanshu-gcp/retriever_container
source venv/bin/activate
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8000
python main.py

