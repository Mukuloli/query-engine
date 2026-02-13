"""
Retrieve relevant schema context from Pinecone for a given natural language query.
Uses Gemini embedding-001 to embed the query, then queries Pinecone for top-k matches.
"""
import os
from dotenv import load_dotenv
from pinecone import Pinecone
from google import genai

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "nl2sql-schema")

# Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)
EMBEDDING_MODEL = "gemini-embedding-001"


def get_query_embedding(text: str) -> list[float]:
    """Embed a user query for retrieval."""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
    )
    return result.embeddings[0].values


def retrieve_schema_context(query: str, top_k: int = 5) -> list[str]:
    """
    Query Pinecone with the user's natural language question and return
    the most relevant schema context strings.

    Args:
        query:  Natural language question from the user.
        top_k:  Number of schema chunks to retrieve.

    Returns:
        List of schema context strings ranked by relevance.
    """
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX_NAME)

    query_vec = get_query_embedding(query)

    results = index.query(
        vector=query_vec,
        top_k=top_k,
        include_metadata=True,
    )

    contexts = []
    for match in results.get("matches", []):
        text = match.get("metadata", {}).get("text", "")
        score = match.get("score", 0)
        if text:
            contexts.append(f"[Relevance: {score:.3f}]\n{text}")

    return contexts
