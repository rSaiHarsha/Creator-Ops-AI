
#retreiver .py 

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

# 1. Setup and Environment
# Adjust this path if your .env is in a different location
load_dotenv(os.path.join(os.path.dirname(__file__), '../../agentic_article_system/.env'))

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
DEFAULT_VERSION = "21" 

# Initialize Qdrant Client and Embeddings
client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")

def get_docs_from_collection(collection_name, topic, k=3):
    """
    Safely retrieves documents from a specific Qdrant collection.
    """
    # Check if collection exists to prevent 404 errors
    if not client.collection_exists(collection_name):
        print(f"⚠️ Warning: Collection '{collection_name}' not found in Qdrant dashboard.")
        return []
        
    try:
        # Use the modern QdrantVectorStore class
        db = QdrantVectorStore(
            client=client, 
            collection_name=collection_name, 
            embedding=embeddings
        )
        return db.similarity_search(topic, k=k)
    except Exception as e:
        print(f"❌ Error accessing {collection_name}: {e}")
        return []

def retrieve_expert(topic, version=DEFAULT_VERSION, k=5):
    """
    Hybrid Retrieval: Pulls from your 'java_foundation' and 'java_java_{version}_features'.
    """
    # MATCHING YOUR DASHBOARD NAMES:
    foundation_col = "java_foundation"
    version_col = f"java_java_{version}_features"
    
    print(f"🔍 Searching in: {foundation_col} and {version_col}")

    # Fetch from both "buckets"
    # We take 2 from foundation and the rest from version features
    foundation_docs = get_docs_from_collection(foundation_col, topic, k=2)
    feature_docs = get_docs_from_collection(version_col, topic, k=k-2)
    
    return foundation_docs + feature_docs

if __name__ == "__main__":
    # Test query
    query = "concurrency"
    print(f"--- Starting Java Expert Retrieval for: {query} ---")
    
    # You can change version to "8", "11", "17", or "21"
    docs = retrieve_expert(query, version="21")
    
    if not docs:
        print("No documents found. Check if your point counts in Qdrant are correct.")
    else:
        print(f"\n✅ Found {len(docs)} relevant documents:")
        for i, d in enumerate(docs, 1):
            url = d.metadata.get("url", "No URL found")
            # This helps identify which collection the result came from
            source_collection = "Foundation" if "foundation" in url else f"Java {DEFAULT_VERSION}"
            print(f"{i}. [{source_collection}] -> {url}")