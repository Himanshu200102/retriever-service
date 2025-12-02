#!/bin/bash
# Complete startup script for the integrated chunking + retriever application
# This script starts all required services in the correct order

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Starting Integrated Application${NC}"
echo -e "${GREEN}========================================${NC}"

# Configuration
CHUNKING_DIR="/home/himanshu-gcp/DataRoom-ai-sheetal"
RETRIEVER_DIR="/home/himanshu-gcp/retriever_container"
AUTH_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1XzI2YWExYjEwMzAifQ.AbXATfRDB9eN1TZnlKiq2PzyeIIeA7oG_HOUZt-Cz_U"

# Step 1: Start Chunking Service (MongoDB, OpenSearch, API)
echo -e "\n${YELLOW}[1/4] Starting Chunking Service...${NC}"
cd "$CHUNKING_DIR"

# Check if containers are already running
if docker ps | grep -q "DataRoom-api\|mongoDataRoom\|opensearchDataRoom"; then
    echo "Chunking service containers already running. Restarting..."
    docker-compose down
fi

# Start chunking service containers
docker-compose up -d mongo opensearch api

echo "Waiting for chunking service dependencies to be ready..."
sleep 10

# Wait for OpenSearch to be ready
echo "Waiting for OpenSearch (chunking) to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:9200 > /dev/null 2>&1; then
        echo -e "${GREEN}✓ OpenSearch (chunking) is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ OpenSearch (chunking) failed to start${NC}"
        exit 1
    fi
    sleep 2
done

# Wait for MongoDB to be ready
echo "Waiting for MongoDB to be ready..."
for i in {1..30}; do
    if docker exec mongoDataRoom mongosh --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ MongoDB is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ MongoDB failed to start${NC}"
        exit 1
    fi
    sleep 2
done

# Wait for chunking API to be ready
echo "Waiting for chunking API to be ready..."
for i in {1..60}; do
    if curl -s http://localhost:8002/docs > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Chunking API is ready on http://localhost:8002${NC}"
        break
    fi
    if [ $i -eq 60 ]; then
        echo -e "${YELLOW}⚠ Chunking API may still be starting...${NC}"
    fi
    sleep 2
done

# Step 2: Start Retriever's OpenSearch
echo -e "\n${YELLOW}[2/4] Starting Retriever's OpenSearch...${NC}"

# Check if retriever's OpenSearch is already running
if docker ps | grep -q "opensearch-retriever"; then
    echo "Retriever's OpenSearch already running. Restarting..."
    docker stop opensearch-retriever || true
    docker rm opensearch-retriever || true
fi

# Start retriever's OpenSearch on port 9201 (to avoid conflict with chunking's OpenSearch on 9200)
docker run -d \
    --name opensearch-retriever \
    -p 9201:9200 \
    -e "discovery.type=single-node" \
    -e "plugins.security.disabled=true" \
    -e "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m" \
    opensearchproject/opensearch:2.11.0

echo "Waiting for retriever's OpenSearch to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:9201 > /dev/null 2>&1; then
        echo -e "${GREEN}✓ OpenSearch (retriever) is ready on http://localhost:9201${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ OpenSearch (retriever) failed to start${NC}"
        exit 1
    fi
    sleep 2
done

# Step 3: Stop any existing retriever service
echo -e "\n${YELLOW}[3/4] Stopping existing retriever service...${NC}"
pkill -f "python.*main.py" || true
sleep 2

# Step 4: Start Retriever Service
echo -e "\n${YELLOW}[4/4] Starting Retriever Service...${NC}"
cd "$RETRIEVER_DIR"

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo -e "${RED}✗ Virtual environment not found. Please create it first.${NC}"
    exit 1
fi

source venv/bin/activate

# Set environment variables
export CHUNKING_SERVICE_AUTH_TOKEN="$AUTH_TOKEN"
export PORT=8001
export CHUNKING_SERVICE_URL=http://localhost:8002
export OPENSEARCH_HOST=localhost
export OPENSEARCH_PORT=9201  # Use port 9201 for retriever's OpenSearch

# Start retriever service in background
echo "Starting retriever service on port 8001..."
nohup python main.py > /tmp/retriever_service.log 2>&1 &
RETRIEVER_PID=$!

echo "Retriever service starting (PID: $RETRIEVER_PID)"
echo "Waiting 5 seconds for service to initialize..."
sleep 5

# Check if retriever service is running
for i in {1..10}; do
    if curl -s http://localhost:8001/health > /dev/null 2>&1 || curl -s http://localhost:8001/ > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Retriever service is running on http://localhost:8001${NC}"
        break
    fi
    if [ $i -eq 10 ]; then
        echo -e "${YELLOW}⚠ Retriever service may still be starting. Check logs: tail -f /tmp/retriever_service.log${NC}"
    fi
    sleep 2
done

# Summary
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}All Services Started Successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Services:"
echo "  • Chunking API:      http://localhost:8002"
echo "  • Retriever API:     http://localhost:8001"
echo "  • Full Demo:         http://localhost:8001/full-demo"
echo "  • OpenSearch (chunking):  http://localhost:9200"
echo "  • OpenSearch (retriever): http://localhost:9201"
echo "  • MongoDB:           localhost:27017"
echo ""
echo "Logs:"
echo "  • Retriever:         tail -f /tmp/retriever_service.log"
echo "  • Chunking API:      docker logs -f DataRoom-api"
echo "  • OpenSearch (retriever): docker logs -f opensearch-retriever"
echo ""
echo "To stop all services:"
echo "  ./stop.sh"
echo ""

