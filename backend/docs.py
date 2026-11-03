from pathlib import Path

from pypdf import PdfReader

from config import EMBED_MODEL, client

RUNBOOK_DIR = Path("runbooks")


def read_file(path: Path) -> str:
    """Return the text of a .md, .txt or .pdf file."""
    if path.suffix.lower() == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Cut text into pieces of about `size` characters that overlap a little."""
    chunks = []
    start = 0
    while start < len(text):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append(piece)
        start += size - overlap
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    """Turn each text into a vector: a list of numbers that captures its meaning."""
    response = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]