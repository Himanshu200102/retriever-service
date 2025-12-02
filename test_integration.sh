#!/bin/bash
# Test script to verify both services are running

echo "=== Testing Services ==="
echo ""

echo "1. Testing Chunking Service (Port 8000)..."
CHUNKING_HEALTH=$(curl -s http://localhost:8000/health 2>&1)
if [ $? -eq 0 ]; then
    echo "✅ Chunking service is running"
    echo "   Response: $CHUNKING_HEALTH"
else
    echo "❌ Chunking service is not running"
fi
echo ""

echo "2. Testing Retriever Service (Port 8001)..."
RETRIEVER_HEALTH=$(curl -s http://localhost:8001/health 2>&1)
if [ $? -eq 0 ]; then
    echo "✅ Retriever service is running"
    echo "   Response: $RETRIEVER_HEALTH"
else
    echo "❌ Retriever service is not running"
fi
echo ""

echo "3. Checking ports..."
netstat -tlnp 2>/dev/null | grep -E ":800[01]" || ss -tlnp 2>/dev/null | grep -E ":800[01]" || echo "Could not check ports"
echo ""

echo "=== Service Status ==="
echo "Chunking Service: http://localhost:8000"
echo "Retriever Service: http://localhost:8001"
echo "Retriever Demo: http://localhost:8001/demo"
echo "Retriever Swagger: http://localhost:8001/docs"





