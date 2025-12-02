#!/bin/bash
# Restart retriever service with auth token

echo "Stopping any running retriever service..."
pkill -f "python.*main.py" || true
sleep 2

echo "Setting environment variables..."
export CHUNKING_SERVICE_AUTH_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1XzI2YWExYjEwMzAiLCJpYXQiOjE3NjM0MzE0OTYsImV4cCI6MTc2MzQ3NDY5Nn0.7PT-HIcdvlnekPnH4L1234xNlosBDYMgFJvm7voSFf0"
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8002

echo "Starting retriever service..."
cd /home/himanshu-gcp/retriever_container
source venv/bin/activate

# Start in background
nohup python main.py > /tmp/retriever_service.log 2>&1 &
RETRIEVER_PID=$!

echo "Retriever service starting (PID: $RETRIEVER_PID)"
echo "Waiting 5 seconds for service to start..."
sleep 5

# Check if it's running
if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "✅ Retriever service is running on http://localhost:8001"
    echo "Logs: tail -f /tmp/retriever_service.log"
else
    echo "⚠️  Service may still be starting. Check logs: tail -f /tmp/retriever_service.log"
fi





