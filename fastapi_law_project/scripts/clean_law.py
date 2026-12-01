import re
import sys
import unicodedata
from pathlib import Path

# Dòng bắt đầu một cấu trúc pháp lý: Chương, Mục, Điều, khoản (1.), điểm (a))
STRUCTURE = re.compile(
    r"^(chương\s+[ivxlc]+|mục\s+\d+|điều\s+\d+[a-zđ]?\.|\d+\.\s|[a-zđ]\)\s)",
    re.IGNORECASE,
)
HEADING = re.compile(r"^(chương\s+[ivxlc]+|mục\s+\d+|điều\s+\d+[a-zđ]?\.)", re.IGNORECASE)
PAGE_NUMBER = re.compile(r"^\s*\d{1,3}\s*$")
FOOTNOTE_MARK = re.compile(r"\[\d{1,3}\]")
INVISIBLE = dict.fromkeys([0x200B, 0x200C, 0x200D, 0xFEFF, 0x00AD])


def clean(text: str, join_lines: bool) -> str:
    # 1. Chuẩn hóa Unicode về NFC (quan trọng với tiếng Việt, tránh chữ có dấu bị tách rời)
    text = unicodedata.normalize("NFC", text)
    text = text.translate(INVISIBLE).replace("\u00a0", " ")
    text = FOOTNOTE_MARK.sub("", text)

    lines = []
    for raw in text.splitlines():
        line = re.sub(r"[ \t]+", " ", raw).strip()
        if not line or PAGE_NUMBER.match(line):
            continue
        lines.append(line)

    if not join_lines:
        return "\n".join(lines) + "\n"

    # Nối các dòng bị ngắt giữa câu (thường gặp ở PDF)
    merged: list[str] = []
    for line in lines:
        if (
            merged
            and not STRUCTURE.match(line)
            and not HEADING.match(merged[-1])
            and not merged[-1].endswith((".", ";", ":"))
        ):
            merged[-1] += " " + line
        else:
            merged.append(line)
    return "\n".join(merged) + "\n"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Cách dùng: python -m scripts.clean_law <vào.txt> <ra.txt> [--join-lines]")
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    result = clean(src.read_text(encoding="utf-8"), "--join-lines" in sys.argv)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(result, encoding="utf-8")
    print(f"Đã ghi {len(result):,} ký tự vào {dst}")