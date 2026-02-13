"""
Embed schema knowledge chunks using Gemini and upsert to Pinecone.

Usage:
    python -m schema.embeddings
"""
import os
import time
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from google import genai

from schema.schema_metadata import SCHEMA_CHUNKS

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "nl2sql-schema")

# Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 3072  # dimension of gemini-embedding-001


def get_gemini_embedding(text: str) -> list[float]:
    """Get embedding vector for a text using Gemini embedding-001."""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
    )
    return result.embeddings[0].values


def create_pinecone_index(pc: Pinecone):
    """Create the Pinecone index if it does not exist."""
    existing = [idx.name for idx in pc.list_indexes()]
    if PINECONE_INDEX_NAME not in existing:
        print(f"Creating Pinecone index '{PINECONE_INDEX_NAME}' (dim={EMBEDDING_DIM}, cosine) ...")
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=EMBEDDING_DIM,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
        # Wait for the index to be ready
        while not pc.describe_index(PINECONE_INDEX_NAME).status["ready"]:
            print("  Waiting for index to become ready ...")
            time.sleep(3)
        print("  Index is ready!")
    else:
        print(f"Index '{PINECONE_INDEX_NAME}' already exists — skipping creation.")


def upsert_schema_vectors(pc: Pinecone):
    """Embed every schema chunk and upsert to Pinecone."""
    index = pc.Index(PINECONE_INDEX_NAME)

    vectors = []
    for chunk in SCHEMA_CHUNKS:
        print(f"  Embedding chunk: {chunk['id']} ...")
        embedding = get_gemini_embedding(chunk["text"])
        vectors.append({
            "id": chunk["id"],
            "values": embedding,
            "metadata": {"text": chunk["text"]},
        })

    print(f"Upserting {len(vectors)} vectors to Pinecone ...")
    index.upsert(vectors=vectors)
    print("Done! Schema vectors are now in Pinecone.")


# ------------------------------------------------------------------
# Main — run with:  python -m schema.embeddings
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 50)
    print("Schema Embedding Pipeline (Gemini -> Pinecone)")
    print("=" * 50)

    pc = Pinecone(api_key=PINECONE_API_KEY)
    create_pinecone_index(pc)
    upsert_schema_vectors(pc)
