from pathlib import Path

import pytest

from app.rag.chunking import DocMeta, chunk_law, parse_articles

DOC = DocMeta(doc_id="test-doc", doc_title="Văn bản thử", version="v0")

SAMPLE = """Chương I
NHỮNG QUY ĐỊNH CHUNG
Điều 1. Phạm vi điều chỉnh
Bộ luật này quy định tiêu chuẩn lao động.
Điều 2. Đối tượng áp dụng
1. Người lao động.
2. Người sử dụng lao động gồm:
a) Doanh nghiệp;
b) Cơ quan.
Chương II
TIỀN LƯƠNG
Mục 1
Quy định chung
Điều 3. Tiền lương
1. Tiền lương là số tiền.
2. Mức lương tối thiểu.
"""


def test_parse_article_numbers():
    assert [a.number for a in parse_articles(SAMPLE)] == [1, 2, 3]


def test_chapter_and_section_metadata():
    a2, a3 = parse_articles(SAMPLE)[1:]
    assert (a2.chapter, a2.chapter_title) == ("I", "NHỮNG QUY ĐỊNH CHUNG")
    assert a2.section == ""
    assert (a3.chapter, a3.chapter_title) == ("II", "TIỀN LƯƠNG")
    assert (a3.section, a3.section_title) == ("1", "Quy định chung")


def test_short_article_is_single_chunk_with_header():
    chunks = [c for c in chunk_law(SAMPLE, DOC) if c.article_number == 2]
    assert len(chunks) == 1
    assert chunks[0].text.startswith("Điều 2. Đối tượng áp dụng")
    assert (chunks[0].clause_from, chunks[0].clause_to) == (1, 2)


def test_unnumbered_paragraph_has_no_clause_number():
    chunk = next(c for c in chunk_law(SAMPLE, DOC) if c.article_number == 1)
    assert chunk.clause_from is None and chunk.clause_to is None
    assert "tiêu chuẩn lao động" in chunk.text


def test_long_article_split_by_clause_not_inside_clause():
    lines = ["Chương I", "Tiêu đề", "Điều 10. Điều dài"]
    clause_texts = []
    for i in range(1, 4):
        text = f"{i}. " + "từ " * 100
        clause_texts.append(text.strip())
        lines.append(text)
    chunks = chunk_law("\n".join(lines), DOC, max_chars=500)

    assert len(chunks) == 3
    assert all(c.text.startswith("Điều 10. Điều dài") for c in chunks)
    assert [(c.clause_from, c.clause_to) for c in chunks] == [(1, 1), (2, 2), (3, 3)]
    for clause in clause_texts:
        assert sum(clause in c.text for c in chunks) == 1
    assert len({c.chunk_id for c in chunks}) == 3


def test_oversized_clause_splits_only_at_point_boundaries():
    point_lines = [f"{chr(ord('a') + i)}) " + "x" * 100 for i in range(4)]
    text = "\n".join(["Chương I", "T", "Điều 5. Điều có điểm", "1. Gồm:", *point_lines])
    chunks = chunk_law(text, DOC, max_chars=250)

    assert len(chunks) > 1
    for line in ["1. Gồm:", *point_lines]:
        assert any(line in c.text for c in chunks), f"mất dòng: {line[:10]}"


def test_no_content_lost():
    chunks = chunk_law(SAMPLE, DOC)
    for needle in ["Người lao động.", "b) Cơ quan.", "Mức lương tối thiểu."]:
        assert any(needle in c.text for c in chunks)


REAL = Path("data/processed/blld_clean.txt")


@pytest.mark.skipif(not REAL.exists(), reason="chưa có dữ liệu thật")
def test_real_law_data():
    chunks = chunk_law(REAL.read_text(encoding="utf-8"), DOC)
    assert len({c.article_number for c in chunks}) == 220
    assert len({c.chunk_id for c in chunks}) == len(chunks)
    article_47 = " ".join(c.text for c in chunks if c.article_number == 47)
    assert "06 tháng liền kề" in article_47