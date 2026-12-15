import re
from dataclasses import asdict, dataclass, field

# Chữ số La Mã phải viết hoa, tránh nhầm với từ như "Chương vi phạm"
CHAPTER_RE = re.compile(r"^Chương\s+((?-i:[IVXLC]+))\b\s*[.:\-–]?\s*(.*)$", re.IGNORECASE)
SECTION_RE = re.compile(r"^Mục\s+(\d+)\b\s*[.:\-–]?\s*(.*)$", re.IGNORECASE)
ARTICLE_RE = re.compile(r"^Điều\s+(\d+)([a-zđ]?)\.\s*(.*)$")
CLAUSE_RE = re.compile(r"^(\d+)\.\s+(.*)$")


@dataclass
class DocMeta:
    doc_id: str
    doc_title: str
    version: str


@dataclass
class Clause:
    number: int | None  # None = đoạn không đánh số (ví dụ đoạn mở đầu của một Điều)
    text: str


@dataclass
class Article:
    number: int
    suffix: str
    title: str
    chapter: str
    chapter_title: str
    section: str
    section_title: str
    clauses: list[Clause] = field(default_factory=list)


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    version: str
    chapter: str
    chapter_title: str
    section: str
    section_title: str
    article_number: int
    article_suffix: str
    article_title: str
    clause_from: int | None
    clause_to: int | None
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


def parse_articles(text: str) -> list[Article]:
    articles: list[Article] = []
    chapter = chapter_title = section = section_title = ""
    pending: str | None = None  # đang chờ dòng tiêu đề của "chapter" hoặc "section"
    current: Article | None = None

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue

        m = CHAPTER_RE.match(line)
        if m:
            current = None
            chapter, chapter_title = m.group(1), m.group(2).strip()
            section = section_title = ""
            pending = "chapter" if not chapter_title else None
            continue

        m = SECTION_RE.match(line)
        if m:
            current = None
            section, section_title = m.group(1), m.group(2).strip()
            pending = "section" if not section_title else None
            continue

        m = ARTICLE_RE.match(line)
        if m:
            pending = None
            current = Article(
                number=int(m.group(1)),
                suffix=m.group(2),
                title=m.group(3).strip(),
                chapter=chapter,
                chapter_title=chapter_title,
                section=section,
                section_title=section_title,
            )
            articles.append(current)
            continue

        if pending == "chapter":
            chapter_title, pending = line, None
            continue
        if pending == "section":
            section_title, pending = line, None
            continue

        if current is None:
            continue  # phần mở đầu trước Chương I

        m = CLAUSE_RE.match(line)
        if m:
            current.clauses.append(Clause(int(m.group(1)), line))
        elif current.clauses:
            current.clauses[-1].text += "\n" + line  # điểm a), b)... hoặc dòng nối tiếp
        else:
            current.clauses.append(Clause(None, line))
    return articles

def _hard_cut(text: str, limit: int) -> list[str]:
    out = []
    while len(text) > limit:
        cut = text.rfind(" ", 0, limit)
        cut = cut if cut > limit // 2 else limit
        out.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    out.append(text)
    return out

POINT_RE = re.compile(r"^[a-zđ]\)\s")

def split_oversized(text: str, limit: int) -> list[str]:
    if len(text) <= limit:
        return [text]
    lead, *rest = text.split("\n")
    if not rest:
        return _hard_cut(text, limit)

    units: list[str] = []
    for line in rest:
        if units and POINT_RE.match(units[-1]) and not POINT_RE.match(line):
            units[-1] += "\n" + line  # đoạn nối tiếp của điểm phía trên
        else:
            units.append(line)

    parts: list[str] = []
    current = lead
    for unit in units:
        if current != lead and len(current) + 1 + len(unit) > limit:
            parts.append(current)
            current = lead
        current = f"{current}\n{unit}"
    parts.append(current)
    return parts


def chunk_article(article: Article, doc: DocMeta, max_chars: int) -> list[Chunk]:
    header = f"Điều {article.number}{article.suffix}. {article.title}".strip()
    room = max(max_chars - len(header) - 1, 1)

    pieces: list[tuple[int | None, str]] = []
    for clause in article.clauses:
        for part in split_oversized(clause.text, room):
            pieces.append((clause.number, part))

    groups: list[list[tuple[int | None, str]]] = []
    group: list[tuple[int | None, str]] = []
    size = len(header)
    for number, part in pieces:
        if group and size + 1 + len(part) > max_chars:
            groups.append(group)
            group, size = [], len(header)
        group.append((number, part))
        size += 1 + len(part)
    if group:
        groups.append(group)
    if not groups:
        groups.append([])  # điều không có nội dung, vẫn giữ lại tiêu đề

    chunks: list[Chunk] = []
    for index, items in enumerate(groups, start=1):
        numbers = [n for n, _ in items if n is not None]
        body = "\n".join(part for _, part in items)
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}:d{article.number}{article.suffix}:c{index}",
                doc_id=doc.doc_id,
                doc_title=doc.doc_title,
                version=doc.version,
                chapter=article.chapter,
                chapter_title=article.chapter_title,
                section=article.section,
                section_title=article.section_title,
                article_number=article.number,
                article_suffix=article.suffix,
                article_title=article.title,
                clause_from=min(numbers) if numbers else None,
                clause_to=max(numbers) if numbers else None,
                text=f"{header}\n{body}" if body else header,
            )
        )
    return chunks


def chunk_law(text: str, doc: DocMeta, max_chars: int = 1200,
              skip: frozenset[int] = frozenset()) -> list[Chunk]:
    chunks: list[Chunk] = []
    for article in parse_articles(text):
        if article.number not in skip:
            chunks.extend(chunk_article(article, doc, max_chars))
    return chunks