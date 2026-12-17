from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_model():
    # import trễ để các module khác (và test) không cần tải thư viện nặng
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(settings.embedding_model)
    model.max_seq_length = 1024  # chunk tối đa ~1200 ký tự, dư sức
    return model


def embed_documents(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    vectors = get_model().encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    return embed_documents([text], batch_size=1)[0]