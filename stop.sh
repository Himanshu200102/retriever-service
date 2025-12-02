#!/bin/bash
# Stop all services for the integrated application

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Stopping all services...${NC}"

# Stop retriever service
echo "Stopping retriever service..."
pkill -f "python.*main.py" || true
sleep 1

# Stop retriever's OpenSearch
echo "Stopping retriever's OpenSearch..."
docker stop opensearch-retriever 2>/dev/null || true
docker rm opensearch-retriever 2>/dev/null || true

# Stop chunking service
echo "Stopping chunking service..."
cd /home/himanshu-gcp/DataRoom-ai-sheetal
docker-compose down 2>/dev/null || true

echo -e "${GREEN}All services stopped.${NC}"


