import glob
import os

import chromadb
from sentence_transformers import SentenceTransformer


# =====================================================
# Configuration
# =====================================================

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
COLLECTION_NAME = "notion"

# =====================================================
# Embedding Model
# =====================================================

# Local embedding model.
# Runs entirely on your machine.
# No API cost.

embedder = SentenceTransformer("all-MiniLM-L6-v2")

# =====================================================
# ChromaDB
# =====================================================

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# =====================================================
# Build Vector Database
# =====================================================

def build_index(corpus_dir="data/corpus"):
    """
    Read every text document,
    split it into chunks,
    generate embeddings,
    and store everything in ChromaDB.

    Run this only when the corpus changes.
    """

    global collection

    # Remove previous collection to avoid duplicates
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.get_or_create_collection(
        COLLECTION_NAME
    )

    documents = []
    embeddings = []
    ids = []
    metadata = []

    for filepath in glob.glob(os.path.join(corpus_dir, "*.txt")):

        filename = os.path.basename(filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

        start = 0
        chunk_number = 0

        while start < len(text):

            chunk = text[start:start + CHUNK_SIZE]

            documents.append(chunk)

            ids.append(
                f"{filename}_{chunk_number}"
            )

            metadata.append({
                "source": filename,
                "chunk": chunk_number
            })

            start += CHUNK_SIZE - CHUNK_OVERLAP
            chunk_number += 1

    embeddings = embedder.encode(documents).tolist()

    collection.add(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadata
    )

    print(f"Indexed {len(documents)} chunks.")


# =====================================================
# Retrieve Relevant Chunks
# =====================================================

def retrieve(query, top_k=3):
    """
    Retrieve the most relevant chunks
    for the user's question.
    """

    query_embedding = embedder.encode(
        [query]
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    return results["documents"][0]