import re
import sys
from collections import Counter
from pathlib import Path

ARTICLE = re.compile(r"^Điều\s+(\d+)([a-zđ]?)\.\s*(.*)$", re.MULTILINE)
CHAPTER = re.compile(r"^Chương\s+([IVXLC]+)\b", re.MULTILINE | re.IGNORECASE)


def show_article(text: str, number: str) -> None:
    pattern = re.compile(
        rf"^Điều\s+{number}\.\s.*?(?=^Điều\s+\d+[a-zđ]?\.\s|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    print(match.group(0) if match else f"Không tìm thấy Điều {number}")


def main(path: str, show: str | None) -> None:
    text = Path(path).read_text(encoding="utf-8")
    articles = [(int(m.group(1)), m.group(2)) for m in ARTICLE.finditer(text)]
    numbers = [n for n, suffix in articles if not suffix]
    print(f"Số chương tìm thấy: {len(CHAPTER.findall(text))}")
    print(f"Số tiêu đề Điều: {len(articles)} (không tính điều có chữ cái như 9a: {len(numbers)})")
    if numbers:
        print(f"Điều nhỏ nhất: {min(numbers)}, lớn nhất: {max(numbers)}")
        missing = sorted(set(range(min(numbers), max(numbers) + 1)) - set(numbers))
        dupes = sorted(n for n, c in Counter(numbers).items() if c > 1)
        print(f"Điều bị thiếu: {missing or 'không'}")
        print(f"Điều bị trùng: {dupes or 'không'}")
        if numbers != sorted(numbers):
            print("CẢNH BÁO: thứ tự Điều không tăng dần, có thể bị xáo trộn.")
    if show:
        print("\n" + "-" * 40)
        show_article(text, show)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Cách dùng: python -m scripts.check_law <file.txt> [số_điều]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)