#!/bin/bash
# Start retriever service with auth token

export CHUNKING_SERVICE_AUTH_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1XzI2YWExYjEwMzAiLCJpYXQiOjE3NjM0MzE0OTYsImV4cCI6MTc2MzQ3NDY5Nn0.7PT-HIcdvlnekPnH4L1234xNlosBDYMgFJvm7voSFf0"
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8002

cd /home/himanshu-gcp/retriever_container
source venv/bin/activate
python main.py





