import os
import re

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)
from azure.search.documents.models import VectorizedQuery

from docs import chunk_text, embed

INDEX = "runbooks"
endpoint = os.environ["SEARCH_ENDPOINT"]
credential = AzureKeyCredential(os.environ["SEARCH_KEY"])
search_client = SearchClient(endpoint, INDEX, credential)


def create_index() -> None:
    """Run once: tell Azure AI Search which fields to store."""
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.STRING, key=True),
        SimpleField(name="source", type=SearchFieldDataType.STRING, filterable=True),
        SearchableField(name="text", type=SearchFieldDataType.STRING),
        SearchField(
            name="vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.SINGLE),
            searchable=True,
            vector_search_dimensions=1536,  # text-embedding-3-small makes 1536 numbers
            vector_search_profile_name="vector-profile",
        ),
    ]
    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
        profiles=[VectorSearchProfile(name="vector-profile", algorithm_configuration_name="hnsw")],
    )
    index = SearchIndex(name=INDEX, fields=fields, vector_search=vector_search)
    SearchIndexClient(endpoint, credential).create_or_update_index(index)


def add_document(name: str, text: str) -> int:
    delete_document(name)
    chunks = chunk_text(text)
    if not chunks:
        return 0
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", name)  # keys allow only letters, digits, _ and -
    search_client.upload_documents(documents=[
        {"id": f"{safe}-{i}", "source": name, "text": chunk, "vector": vector}
        for i, (chunk, vector) in enumerate(zip(chunks, embed(chunks)))
    ])
    return len(chunks)


def delete_document(name: str) -> None:
    quoted = name.replace("'", "''")
    old = search_client.search(search_text="*", filter=f"source eq '{quoted}'", select=["id"], top=1000)
    keys = [{"id": doc["id"]} for doc in old]
    if keys:
        search_client.delete_documents(documents=keys)


def list_documents() -> list[str]:
    results = search_client.search(search_text="*", select=["source"], top=1000)
    return sorted({doc["source"] for doc in results})


def search(query: str, k: int = 3) -> list[dict]:
    """Hybrid search: Azure runs a keyword search and a vector search and merges the results."""
    vector_query = VectorizedQuery(vector=embed([query])[0], k_nearest_neighbors=k, fields="vector")
    results = search_client.search(
        search_text=query, vector_queries=[vector_query], select=["text", "source"], top=k
    )
    return [
        {"text": r["text"], "source": r["source"], "score": round(r["@search.score"], 3)}
        for r in results
    ]