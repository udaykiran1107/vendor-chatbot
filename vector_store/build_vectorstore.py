import json
import os
from dotenv import load_dotenv
load_dotenv()
import chromadb
from chromadb.config import Settings
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

DATA_FILE = "varun_products_full.json"
VECTOR_DIR = "vector_store/chroma_db"

def load_products():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def build_vector_store():
    products = load_products()

    product_texts = [
        f"Name: {p['name']}\nCategory: {p['category']}\nURL: {p['url']}"
        for p in products
    ]

    ids = [f"prod_{i}" for i in range(len(products))]

    print("📦 Initializing ChromaDB (local)...")
    client = chromadb.PersistentClient(
        path=VECTOR_DIR,
        settings=Settings(anonymized_telemetry=False)
    )

    # Use OpenAI embedding function (requires OPENAI_API_KEY in .env)
    # Try both CHROMA_OPENAI_API_KEY and OPENAI_API_KEY for compatibility
    api_key = os.getenv("CHROMA_OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Neither CHROMA_OPENAI_API_KEY nor OPENAI_API_KEY is set in the environment.")
    openai_ef = OpenAIEmbeddingFunction(api_key=api_key, model_name="text-embedding-ada-002")

    collection = client.get_or_create_collection(
        name="varun_products",
        embedding_function=openai_ef,
        metadata={"hnsw:space": "cosine"}
    )

    print("📌 Adding product embeddings...")
    collection.add(
        ids=ids,
        documents=product_texts
    )

    print(f"✔ Vector DB saved to → {VECTOR_DIR}")

if __name__ == "__main__":
    build_vector_store()