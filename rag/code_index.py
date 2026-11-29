"""Local ChromaDB index using Sentence Transformers embeddings."""
from pathlib import Path
from typing import Iterable
import hashlib

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction


class CodeIndex:
    def __init__(self, persist_dir: str = ".chroma", embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.embedding = SentenceTransformerEmbeddingFunction(model_name=embedding_model)
        self.collection = self.client.get_or_create_collection(
            name="project_code", embedding_function=self.embedding,
            metadata={"hnsw:space": "cosine"},
        )

    def index_files(self, files: Iterable[tuple[str, str]]) -> int:
        ids, docs, metadata = [], [], []
        for path, content in files:
            for number, chunk in enumerate(_chunks(content)):
                if not chunk.strip():
                    continue
                ids.append(hashlib.sha1(f"{path}:{number}:{chunk}".encode()).hexdigest())
                docs.append(chunk)
                metadata.append({"path": path, "chunk": number})
        if ids:
            self.collection.upsert(ids=ids, documents=docs, metadatas=metadata)
        return len(ids)

    def search(self, query: str, limit: int = 4) -> list[dict]:
        if not query.strip() or self.collection.count() == 0:
            return []
        result = self.collection.query(query_texts=[query], n_results=min(limit, self.collection.count()))
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        return [{"text": doc, "path": meta.get("path", "unknown")} for doc, meta in zip(docs, metas)]


def _chunks(text: str, size: int = 100, overlap: int = 15) -> list[str]:
    """Chunk source by lines so retrieved context retains useful boundaries."""
    lines = text.splitlines()
    if not lines:
        return []
    chunks = []
    for start in range(0, len(lines), size - overlap):
        part = "\n".join(lines[start:start + size])
        chunks.append(part)
    return chunks
