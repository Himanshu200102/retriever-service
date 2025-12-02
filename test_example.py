"""Example script to test the retriever service."""
import requests
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    response = requests.get(f"{BASE_URL}/health")
    print("Health Check:", response.json())


def test_ingest_chunks():
    """Test chunk ingestion."""
    url = f"{BASE_URL}/chunks/ingest"
    data = {
        "projectid": "p_123",
        "fileid": "f_456",
        "file_version_id": "vf_789_3",
        "chunks": [
            {
                "chunk_ref": "c_00017",
                "text": "This is a sample chunk about the introduction and scope of the project. It contains important information about the objectives and goals.",
                "section_path": ["1. Intro", "Scope"],
                "object_type": "narrative",
                "page_range": [3, 4],
                "caption": None,
                "metadata": None
            },
            {
                "chunk_ref": "c_00018",
                "text": "This chunk discusses the methodology used in the research. It explains the experimental setup and data collection procedures.",
                "section_path": ["2. Methodology"],
                "object_type": "narrative",
                "page_range": [5, 6],
                "caption": None,
                "metadata": None
            },
            {
                "chunk_ref": "c_00019",
                "text": "Table showing experimental results with various parameters and outcomes.",
                "section_path": ["3. Results"],
                "object_type": "table",
                "page_range": [10, 10],
                "caption": "Experimental Results Summary",
                "metadata": {
                    "num_rows": 15,
                    "num_cols": 5,
                    "has_header": True
                }
            },
            {
                "chunk_ref": "c_00020",
                "text": "Figure illustrating the data flow diagram for the system architecture.",
                "section_path": ["4. Architecture"],
                "object_type": "figure",
                "page_range": [12, 12],
                "caption": "System Architecture Diagram",
                "metadata": {
                    "figure_type": "diagram"
                }
            }
        ]
    }
    response = requests.post(url, json=data)
    print("Ingest Response:", json.dumps(response.json(), indent=2))


def test_query_file_specific():
    """Test file-specific query."""
    url = f"{BASE_URL}/chunks/query/file/f_456"
    params = {
        "query": "What is the scope?",
        "projectid": "p_123",
        "max_results": 5
    }
    response = requests.post(url, params=params)
    print("File-Specific Query Response:", json.dumps(response.json(), indent=2))


def test_query_global():
    """Test global query."""
    url = f"{BASE_URL}/chunks/query/global"
    params = {
        "query": "What is the methodology?",
        "projectid": "p_123",
        "max_results": 10
    }
    response = requests.post(url, params=params)
    print("Global Query Response:", json.dumps(response.json(), indent=2))


def test_query_generic():
    """Test generic query endpoint."""
    url = f"{BASE_URL}/chunks/query"
    data = {
        "query": "introduction",
        "projectid": "p_123",
        "fileid": "f_456",
        "max_results": 5
    }
    response = requests.post(url, json=data)
    print("Generic Query Response:", json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    print("Testing Retriever Service\n")
    print("=" * 50)
    
    print("\n1. Health Check:")
    test_health()
    
    print("\n2. Ingest Chunks:")
    test_ingest_chunks()
    
    print("\n3. File-Specific Query:")
    test_query_file_specific()
    
    print("\n4. Global Query:")
    test_query_global()
    
    print("\n5. Generic Query:")
    test_query_generic()



