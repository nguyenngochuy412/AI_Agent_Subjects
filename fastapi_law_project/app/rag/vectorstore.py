import json

import chromadb

from app.core.config import settings

COLLECTION_NAME = "blld"


def sanitize_metadata(meta: dict) -> dict:
    """Chroma chỉ nhận str/int/float/bool. None -> -1, danh sách -> chuỗi JSON."""
    clean: dict = {}
    for key, value in meta.items():
        if value is None:
            clean[key] = -1
        elif isinstance(value, (str, int, float, bool)):
            clean[key] = value
        else:
            clean[key] = json.dumps(value, ensure_ascii=False)
    return clean


def get_collection(
    path: str | None = None,
    name: str = COLLECTION_NAME,
    reset: bool = False,
):
    client = chromadb.PersistentClient(path=path or settings.index_path)
    if reset:
        existing = {getattr(c, "name", c) for c in client.list_collections()}
        if name in existing:
            client.delete_collection(name)
    try:
        return client.get_or_create_collection(
            name=name,
            embedding_function=None,  # tự đưa vector vào, không dùng embedding mặc định
            configuration={"hnsw": {"space": "cosine"}},
        )
    except TypeError:  # bản Chroma cũ hơn dùng metadata
        return client.get_or_create_collection(
            name=name,
            embedding_function=None,
            metadata={"hnsw:space": "cosine"},
        )