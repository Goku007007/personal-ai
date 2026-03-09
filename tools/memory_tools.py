"""Memory tools — ChromaDB-backed long-term memory. All data stored in data/ folder."""

import os
import chromadb
from langchain_core.tools import tool

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

_client = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        os.makedirs(DATA_DIR, exist_ok=True)
        _client = chromadb.PersistentClient(path=os.path.join(DATA_DIR, "memory"))
        _collection = _client.get_or_create_collection("jarvis_memory")
    return _collection


@tool
def remember(fact: str) -> str:
    """Store a fact or piece of information in long-term memory. Use this when the user asks you to remember something."""
    collection = _get_collection()
    doc_id = f"mem_{collection.count()}"
    collection.add(documents=[fact], ids=[doc_id])
    return f"Got it — I'll remember that: '{fact}'"


@tool
def recall(query: str) -> str:
    """Search long-term memory for relevant information. Use this when the user asks about something they previously told you."""
    collection = _get_collection()
    if collection.count() == 0:
        return "I don't have any memories stored yet."
    results = collection.query(query_texts=[query], n_results=5)
    if not results["documents"] or not results["documents"][0]:
        return "I couldn't find anything relevant in my memory."
    memories = results["documents"][0]
    return "Here's what I remember:\n" + "\n".join(f"• {m}" for m in memories)
