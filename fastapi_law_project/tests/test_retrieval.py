from app.rag.retriever import citation, retrieve
from app.rag.vectorstore import get_collection, sanitize_metadata


def test_sanitize_metadata():
    meta = sanitize_metadata({"a": None, "b": "x", "c": 3, "d": [1, 2]})
    assert meta == {"a": -1, "b": "x", "c": 3, "d": "[1, 2]"}


def test_citation_with_clause_range():
    meta = {
        "article_number": 47,
        "article_suffix": "",
        "article_title": "Trợ cấp mất việc làm",
        "clause_from": 1,
        "clause_to": 4,
    }
    assert citation(meta) == "Điều 47, khoản 1-4 (Trợ cấp mất việc làm)"


def test_citation_without_clause_number():
    meta = {
        "article_number": 1,
        "article_suffix": "",
        "article_title": "Phạm vi điều chỉnh",
        "clause_from": -1,
        "clause_to": -1,
    }
    assert citation(meta) == "Điều 1 (Phạm vi điều chỉnh)"


def test_retrieve_returns_nearest_first(tmp_path):
    collection = get_collection(
        path=str(tmp_path / "idx"), name="test_collection", reset=True
    )
    collection.add(
        ids=["a", "b", "c"],
        documents=["A", "B", "C"],
        embeddings=[[1.0, 0.0], [0.0, 1.0], [0.7, 0.7]],
        metadatas=[{"article_number": i} for i in (1, 2, 3)],
    )
    hits = retrieve("bất kỳ", k=3, collection=collection, embed=lambda q: [1.0, 0.1])

    assert [h.chunk_id for h in hits] == ["a", "c", "b"]
    assert hits[0].score > hits[1].score > hits[2].score