# Demo Guide - CRE Firm Retriever Service

This guide will help you run and test the retriever service with CRE (Commercial Real Estate) firm demo data.

## Prerequisites

1. Python 3.11+ installed
2. OpenSearch running (or use Docker Compose)

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Start OpenSearch and the service:**
   ```bash
   cd retriever_container
   docker-compose -f docker-compose.example.yml up -d
   ```

   This will start:
   - OpenSearch on port 9200
   - Retriever service on port 8000
   - OpenSearch Dashboards on port 5601

2. **Wait for services to be ready** (about 30 seconds)

3. **Load demo chunks:**
   ```bash
   python load_demo.py
   ```

4. **Open the demo UI:**
   - Open `demo.html` in your web browser
   - Or use the API directly

### Option 2: Manual Setup

1. **Start OpenSearch** (if not using Docker):
   ```bash
   # Using Docker
   docker run -d -p 9200:9200 -p 9600:9600 \
     -e "discovery.type=single-node" \
     -e "plugins.security.disabled=true" \
     -e "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m" \
     opensearchproject/opensearch:2.11.0
   ```

2. **Set up Python environment:**
   ```bash
   cd retriever_container
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment** (optional):
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

4. **Start the service:**
   ```bash
   python main.py
   ```

   The service will start on `http://localhost:8000`

5. **In another terminal, load demo chunks:**
   ```bash
   source venv/bin/activate  # If using venv
   python load_demo.py
   ```

## Testing the Service

### Using the Demo HTML UI

1. Open `demo.html` in your web browser
2. Click "Check Service Health" to verify the service is running
3. Click "Load CRE Demo Chunks" to ingest the demo data
4. Enter a query like "What are the key services offered by CRE firms?"
5. Select query type (Global or File-Specific)
6. Click "Search Chunks" to see results

### Using the Command Line Script

```bash
python load_demo.py
```

This script will:
- Check service health
- Load 15 CRE firm demo chunks
- Run test queries to demonstrate functionality

### Using curl

**Check health:**
```bash
curl http://localhost:8000/health
```

**Load demo chunks:**
```bash
curl -X POST http://localhost:8000/chunks/ingest \
  -H "Content-Type: application/json" \
  -d @- << EOF
{
  "projectid": "cre_project_001",
  "fileid": "cre_firm_data",
  "file_version_id": "vf_001_1",
  "chunks": [...]
}
EOF
```

**Query chunks (Global):**
```bash
curl -X POST "http://localhost:8000/chunks/query/global?query=What%20are%20the%20key%20services&projectid=cre_project_001&max_results=5"
```

**Query chunks (File-specific):**
```bash
curl -X POST "http://localhost:8000/chunks/query/file/cre_firm_data?query=property%20management&projectid=cre_project_001&max_results=5"
```

## Demo Chunks Overview

The demo includes 15 chunks covering:

1. **Services Overview** - Introduction to CRE firm services
2. **Property Management** - Day-to-day property operations
3. **Leasing** - Tenant and landlord representation
4. **Investment Advisory** - Buying, selling, and portfolio management
5. **Research & Analytics** - Market analysis and reporting
6. **Valuation** - Property appraisals and valuations
7. **Transaction Management** - Deal coordination
8. **Asset Management** - Long-term value maximization
9. **Leading Firms** - Top CRE firms by revenue
10. **Technology** - PropTech and digital transformation
11. **Office Market** - Office market statistics (table)
12. **Retail Market** - Retail market trends
13. **Industrial Market** - Warehouse and distribution
14. **Multifamily Market** - Residential rental market
15. **Investment Sales** - Transaction activity

## Example Queries to Try

- "What are the key services offered by CRE firms?"
- "What is the office market vacancy rate?"
- "Which are the top CRE firms by revenue?"
- "What services do CRE firms provide for property management?"
- "How is technology transforming CRE services?"
- "What are the current market trends for industrial properties?"

## API Endpoints

- `GET /health` - Health check
- `POST /chunks/ingest` - Ingest chunks
- `POST /chunks/query/global` - Global query (all files)
- `POST /chunks/query/file/{fileid}` - File-specific query
- `POST /chunks/query` - Generic query endpoint
- `DELETE /chunks/file/{fileid}` - Delete file chunks

## Troubleshooting

**Service won't start:**
- Check if OpenSearch is running: `curl http://localhost:9200`
- Check if port 8000 is available
- Review logs for errors

**Can't connect to OpenSearch:**
- Verify OpenSearch is running
- Check `OPENSEARCH_HOST` and `OPENSEARCH_PORT` in `.env`
- For Docker, ensure containers are on the same network

**No results from queries:**
- Make sure chunks were ingested successfully
- Check that `projectid` matches
- Verify chunks are active (`is_active: true`)

**CORS errors in browser:**
- The service allows all origins by default
- If issues persist, check browser console for details

## Next Steps

- Modify demo chunks to test different scenarios
- Add more files to test multi-file queries
- Experiment with filters (object_type, page_range)
- Integrate with your chunking service
- Connect to your LLM service for full RAG pipeline

