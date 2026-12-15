import json
import statistics
import sys
from pathlib import Path

from app.rag.chunking import DocMeta, chunk_law

DOC = DocMeta(
    doc_id="blld-vbhn125-2025",
    doc_title="Bộ luật Lao động (văn bản hợp nhất 125/VBHN-VPQH/2025)",
    version="vbhn-125-2025",
)


def main(src: str, dst: str, max_chars: int, skip: frozenset[int]) -> None:
    text = Path(src).read_text(encoding="utf-8")
    chunks = chunk_law(text, DOC, max_chars, skip=skip)

    out = Path(dst)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")

    lengths = [len(c.text) for c in chunks]
    over = [c for c in chunks if len(c.text) > max_chars]
    print(f"Số chunk: {len(chunks)}")
    print(f"Độ dài ký tự: nhỏ nhất {min(lengths)}, trung vị {int(statistics.median(lengths))}, lớn nhất {max(lengths)}")
    print(f"Chunk vượt {max_chars} ký tự: {len(over)}")
    for c in over[:5]:
        print(f"  - {c.chunk_id} ({len(c.text)} ký tự)")
    print(f"Đã ghi {out}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Cách dùng: python -m scripts.build_chunks <vào.txt> <ra.jsonl> [max_chars] [điều bỏ qua, vd 219]")
    max_chars = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
    skip = frozenset(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else frozenset()
    main(sys.argv[1], sys.argv[2], max_chars, skip)