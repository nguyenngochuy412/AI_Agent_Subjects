from collections.abc import Callable
from dataclasses import dataclass

from app.rag.embedding import embed_query
from app.rag.vectorstore import get_collection


@dataclass
class Hit:
    chunk_id: str
    score: float  # độ tương đồng cosine, càng gần 1 càng giống
    text: str
    metadata: dict


def citation(meta: dict) -> str:
    base = f"Điều {meta['article_number']}{meta.get('article_suffix', '')}"
    low, high = meta.get("clause_from", -1), meta.get("clause_to", -1)
    if low != -1:
        base += f", khoản {low}" if low == high else f", khoản {low}-{high}"
    return f"{base} ({meta.get('article_title', '')})"


def retrieve(
    question: str,
    k: int = 5,
    collection=None,
    embed: Callable[[str], list[float]] = embed_query,
) -> list[Hit]:
    collection = collection or get_collection()
    vector = [float(x) for x in embed(question)]
    result = collection.query(
        query_embeddings=[vector],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    return [
        Hit(chunk_id=cid, score=1.0 - dist, text=doc, metadata=meta)
        for cid, doc, meta, dist in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]