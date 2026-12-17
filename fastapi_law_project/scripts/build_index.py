import json
import sys
import time
from pathlib import Path

from app.core.config import settings
from app.rag.embedding import embed_documents
from app.rag.vectorstore import get_collection, sanitize_metadata


def main(src: str, batch_size: int = 16) -> None:
    with Path(src).open(encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f if line.strip()]

    print(f"Model: {settings.embedding_model}")
    print(f"Số chunk: {len(chunks)}")
    collection = get_collection(reset=True)

    start = time.time()
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c["text"] for c in batch]
        collection.add(
            ids=[c["chunk_id"] for c in batch],
            documents=texts,
            embeddings=embed_documents(texts, batch_size=batch_size),
            metadatas=[
                sanitize_metadata({k: v for k, v in c.items() if k != "text"})
                for c in batch
            ],
        )
        print(f"  {min(i + batch_size, len(chunks))}/{len(chunks)}", end="\r")

    print(f"\nXong: {collection.count()} vector trong {time.time() - start:.0f} giây")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Cách dùng: python -m scripts.build_index <chunks.jsonl>")
    main(sys.argv[1])