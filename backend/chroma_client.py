import chromadb
from chromadb.config import Settings
import os

VECTOR_DIR = os.path.join(os.path.dirname(__file__), '..', 'vector_store', 'chroma_db')

def get_chroma_collection():
    """Get or create ChromaDB collection for product search"""
    try:
        client = chromadb.PersistentClient(
            path=VECTOR_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        collection = client.get_or_create_collection(
            name="varun_products",
            metadata={"hnsw:space": "cosine"}
        )
        return collection
    except Exception as e:
        print(f"⚠ ChromaDB unavailable: {e}")
        return None