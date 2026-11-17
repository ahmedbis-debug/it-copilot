import chromadb

from docs import chunk_text, embed

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(
    name="runbooks",
    configuration={"hnsw": {"space": "cosine"}},
    embedding_function=None,  # we make the vectors ourselves with embed()
)


def add_document(name: str, text: str) -> int:
    """Save a document as chunks + vectors. Returns how many chunks were saved."""
    delete_document(name)  # replace an older copy with the same name
    chunks = chunk_text(text)
    if not chunks:
        return 0
    collection.add(
        ids=[f"{name}-{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=embed(chunks),
        metadatas=[{"source": name} for _ in chunks],
    )
    return len(chunks)


def delete_document(name: str) -> None:
    collection.delete(where={"source": name})


def list_documents() -> list[str]:
    metadatas = collection.get(include=["metadatas"])["metadatas"]
    return sorted({m["source"] for m in metadatas})


def search(query: str, k: int = 3) -> list[dict]:
    """Return the k chunks whose meaning is closest to the query."""
    results = collection.query(query_embeddings=embed([query]), n_results=k)
    hits = []
    for text, meta, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        hits.append({"text": text, "source": meta["source"], "score": round(1 - distance, 3)})
    return hits