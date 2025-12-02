#!/usr/bin/env python3
"""Script to load CRE firm demo chunks into the retriever service."""
import requests
import json
import sys

API_BASE = "http://localhost:8000"


def get_demo_chunks():
    """Return demo chunks related to CRE firms."""
    return [
        {
            "chunk_ref": "cre_001",
            "text": "Commercial Real Estate (CRE) firms provide comprehensive property management, leasing, and investment advisory services. Leading firms like CBRE, JLL, and Cushman & Wakefield offer end-to-end solutions for office buildings, retail spaces, industrial properties, and multifamily residential complexes. These firms help clients navigate complex real estate transactions, optimize property performance, and maximize investment returns through strategic planning and market analysis.",
            "section_path": ["Introduction", "Services Overview"],
            "object_type": "narrative",
            "page_range": [1, 1],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_002",
            "text": "Property management services include tenant relations, maintenance coordination, financial reporting, and lease administration. CRE firms handle day-to-day operations for property owners, ensuring compliance with regulations, managing vendor relationships, and maintaining property value. They provide detailed monthly reports on occupancy rates, rental income, expenses, and capital improvements. Effective property management is crucial for preserving asset value and ensuring steady cash flow.",
            "section_path": ["Services", "Property Management"],
            "object_type": "narrative",
            "page_range": [2, 2],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_003",
            "text": "Leasing services encompass tenant representation, landlord representation, and lease negotiations. CRE brokers help tenants find suitable office, retail, or industrial space while negotiating favorable lease terms. For landlords, they market available spaces, screen potential tenants, and structure lease agreements. Key considerations include base rent, escalations, tenant improvement allowances, and lease duration. Successful leasing requires deep market knowledge and strong negotiation skills.",
            "section_path": ["Services", "Leasing"],
            "object_type": "narrative",
            "page_range": [3, 3],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_004",
            "text": "Investment advisory services help clients make informed decisions about buying, selling, or holding commercial real estate assets. CRE firms provide market research, property valuations, due diligence, and transaction structuring. They analyze market trends, cap rates, NOI (Net Operating Income), and potential returns. Investment advisors work with institutional investors, private equity firms, and high-net-worth individuals to build and manage real estate portfolios.",
            "section_path": ["Services", "Investment Advisory"],
            "object_type": "narrative",
            "page_range": [4, 4],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_005",
            "text": "Market analysis and research are fundamental to CRE services. Firms maintain extensive databases of property transactions, lease rates, vacancy rates, and market trends. They produce quarterly and annual market reports covering office, retail, industrial, and multifamily sectors. Research teams track absorption rates, new construction, and economic indicators that impact real estate markets. This data-driven approach helps clients make strategic decisions.",
            "section_path": ["Services", "Research & Analytics"],
            "object_type": "narrative",
            "page_range": [5, 5],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_006",
            "text": "Valuation services include appraisals, property tax appeals, and portfolio valuations. CRE firms employ certified appraisers who use income, sales comparison, and cost approaches to determine property values. They prepare detailed valuation reports for acquisitions, dispositions, financing, and accounting purposes. Accurate valuations are essential for transactions, loan underwriting, and financial reporting.",
            "section_path": ["Services", "Valuation"],
            "object_type": "narrative",
            "page_range": [6, 6],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_007",
            "text": "Transaction management involves coordinating complex real estate deals from initial negotiation through closing. CRE firms handle due diligence, contract negotiations, financing coordination, and closing logistics. They work with attorneys, lenders, inspectors, and other professionals to ensure smooth transactions. Transaction managers track deadlines, manage documentation, and resolve issues that arise during the deal process.",
            "section_path": ["Services", "Transaction Management"],
            "object_type": "narrative",
            "page_range": [7, 7],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_008",
            "text": "Asset management focuses on maximizing property value and investment returns over the long term. CRE asset managers develop strategic plans for properties, oversee capital improvements, and make recommendations on hold/sell decisions. They monitor property performance against budget and market benchmarks, identify value-add opportunities, and coordinate with property managers and leasing teams. Effective asset management requires balancing short-term cash flow with long-term value creation.",
            "section_path": ["Services", "Asset Management"],
            "object_type": "narrative",
            "page_range": [8, 8],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_009",
            "text": "Top CRE firms by revenue include CBRE Group ($27.7B), JLL ($20.9B), Cushman & Wakefield ($9.4B), Colliers International ($4.5B), and Newmark Group ($2.8B). These firms operate globally with thousands of employees and offices in major markets worldwide. They serve a diverse client base including corporations, institutional investors, government entities, and individual property owners. Market leadership requires scale, expertise, and strong client relationships.",
            "section_path": ["Industry Overview", "Leading Firms"],
            "object_type": "narrative",
            "page_range": [9, 9],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_010",
            "text": "Technology adoption is transforming CRE services. Firms are implementing AI-powered analytics, virtual property tours, blockchain for transactions, and IoT sensors for smart buildings. PropTech solutions help automate property management, improve tenant experience, and provide real-time insights. Leading CRE firms are investing heavily in technology to enhance service delivery, reduce costs, and gain competitive advantages. Digital transformation is reshaping how real estate services are delivered.",
            "section_path": ["Industry Trends", "Technology"],
            "object_type": "narrative",
            "page_range": [10, 10],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_011",
            "text": "Office Market Performance Q4 2024: National vacancy rate 18.2%, down from 18.5% in Q3. Average asking rent $38.50/sqft, up 2.1% YoY. Net absorption positive 12.5M sqft. New construction deliveries 15.2M sqft. Class A properties showing strongest demand with 14.8% vacancy. Suburban markets outperforming CBD with 16.1% vs 20.3% vacancy. Technology and finance sectors driving demand.",
            "section_path": ["Market Data", "Office Market"],
            "object_type": "table",
            "page_range": [11, 11],
            "caption": "Q4 2024 Office Market Statistics",
            "metadata": {
                "num_rows": 7,
                "num_cols": 2,
                "has_header": True
            }
        },
        {
            "chunk_ref": "cre_012",
            "text": "Retail Market Trends: Neighborhood and community centers showing resilience with 5.2% vacancy. Power centers at 6.8% vacancy. Regional malls facing challenges at 9.4% vacancy. Average retail rent $23.40/sqft. E-commerce impact stabilizing as retailers focus on omnichannel strategies. Grocery-anchored centers performing best. Experiential retail and food & beverage driving foot traffic.",
            "section_path": ["Market Data", "Retail Market"],
            "object_type": "narrative",
            "page_range": [12, 12],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_013",
            "text": "Industrial Market Overview: Warehouse and distribution space in high demand with 3.8% vacancy nationally. E-commerce and supply chain optimization driving growth. Average industrial rent $7.85/sqft, up 8.2% YoY. Net absorption 45.3M sqft in Q4. Cold storage and data centers showing exceptional growth. Last-mile distribution facilities commanding premium rents in urban markets.",
            "section_path": ["Market Data", "Industrial Market"],
            "object_type": "narrative",
            "page_range": [13, 13],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_014",
            "text": "Multifamily Market Analysis: National vacancy rate 5.1%, near historic lows. Average rent $1,850/month, up 4.3% YoY. Strong demand from millennials and Gen Z entering prime renting years. Supply constraints in many markets. Class A properties in urban cores showing 4.2% vacancy. Affordable housing shortage creating opportunities for workforce housing development.",
            "section_path": ["Market Data", "Multifamily Market"],
            "object_type": "narrative",
            "page_range": [14, 14],
            "caption": None,
            "metadata": None
        },
        {
            "chunk_ref": "cre_015",
            "text": "Investment Sales Activity: Total transaction volume $156B in 2024, down 18% from 2023 peak. Cap rates averaging 5.2% for core assets, up 50bps. Value-add and opportunistic strategies gaining favor. Foreign capital flows decreasing. Private equity and institutional investors remain active. Distressed asset opportunities emerging in select markets.",
            "section_path": ["Market Data", "Investment Sales"],
            "object_type": "narrative",
            "page_range": [15, 15],
            "caption": None,
            "metadata": None
        }
    ]


def check_health():
    """Check if the service is healthy."""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print("✅ Service is healthy!")
                return True
            else:
                print(f"⚠️  Service status: {data.get('status')}")
                return False
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to service: {e}")
        print(f"   Make sure the service is running at {API_BASE}")
        return False


def load_demo_chunks(project_id="cre_project_001", file_id="cre_firm_data", file_version_id="vf_001_1"):
    """Load demo chunks into the service."""
    print(f"\n📥 Loading demo chunks...")
    print(f"   Project ID: {project_id}")
    print(f"   File ID: {file_id}")
    print(f"   File Version ID: {file_version_id}")
    
    chunks = get_demo_chunks()
    print(f"   Number of chunks: {len(chunks)}")
    
    try:
        response = requests.post(
            f"{API_BASE}/chunks/ingest",
            json={
                "projectid": project_id,
                "fileid": file_id,
                "file_version_id": file_version_id,
                "chunks": chunks
            },
            timeout=30
        )
        
        if response.status_code == 201:
            data = response.json()
            if data.get("success"):
                print(f"✅ Successfully ingested {data.get('indexed')} chunks!")
                if data.get("errors"):
                    print(f"⚠️  Errors: {data.get('errors')}")
                return True
            else:
                print(f"❌ Ingestion failed: {data}")
                return False
        else:
            print(f"❌ Ingestion failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Error ingesting chunks: {e}")
        return False


def query_chunks(query, project_id="cre_project_001", file_id=None, max_results=10):
    """Query chunks from the service."""
    print(f"\n🔎 Querying chunks...")
    print(f"   Query: {query}")
    print(f"   Project ID: {project_id}")
    if file_id:
        print(f"   File ID: {file_id}")
    
    try:
        if file_id:
            url = f"{API_BASE}/chunks/query/file/{file_id}"
            params = {
                "query": query,
                "projectid": project_id,
                "max_results": max_results
            }
        else:
            url = f"{API_BASE}/chunks/query/global"
            params = {
                "query": query,
                "projectid": project_id,
                "max_results": max_results
            }
        
        response = requests.post(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data.get('total_results')} results\n")
            
            for i, chunk in enumerate(data.get("chunks", []), 1):
                print(f"Result {i}:")
                print(f"  Chunk Ref: {chunk.get('chunk_ref')}")
                print(f"  Score: {chunk.get('score'):.4f}")
                print(f"  Type: {chunk.get('object_type')}")
                print(f"  Pages: {chunk.get('page_range')}")
                if chunk.get('caption'):
                    print(f"  Caption: {chunk.get('caption')}")
                print(f"  Text: {chunk.get('text')[:150]}...")
                print()
            
            return True
        else:
            print(f"❌ Query failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Error querying chunks: {e}")
        return False


def main():
    """Main function."""
    print("=" * 60)
    print("🏢 CRE Firm Demo Chunks Loader")
    print("=" * 60)
    
    # Check health
    if not check_health():
        sys.exit(1)
    
    # Load demo chunks
    if not load_demo_chunks():
        sys.exit(1)
    
    # Test queries
    print("\n" + "=" * 60)
    print("Testing Queries")
    print("=" * 60)
    
    test_queries = [
        ("What are the key services offered by CRE firms?", None),
        ("What is the office market vacancy rate?", None),
        ("Which are the top CRE firms by revenue?", None),
        ("What services do CRE firms provide?", "cre_firm_data"),
    ]
    
    for query, file_id in test_queries:
        query_chunks(query, file_id=file_id, max_results=3)
        print("-" * 60)
    
    print("\n✅ Demo completed successfully!")
    print(f"\n💡 You can also test using the demo.html file:")
    print(f"   Open demo.html in your browser and interact with the UI")


if __name__ == "__main__":
    main()

