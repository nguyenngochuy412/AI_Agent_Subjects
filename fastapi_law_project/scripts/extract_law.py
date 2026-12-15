import sys
from pathlib import Path


def extract_docx(path: Path) -> str:
    from docx import Document

    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_pdf(path: Path) -> str:
    import fitz  # PyMuPDF

    with fitz.open(path) as pdf:
        return "\n".join(page.get_text() for page in pdf)


def main(src: str, dst: str) -> None:
    src_path, dst_path = Path(src), Path(dst)
    suffix = src_path.suffix.lower()#Lấy phần mở rộng (.docx, .pdf) và hạ về chữ thường (để .DOCX hay .Docx đều nhận)
    if suffix == ".docx":
        text = extract_docx(src_path)
    elif suffix == ".pdf":
        text = extract_pdf(src_path)
    else:
        sys.exit("Chỉ hỗ trợ .docx hoặc .pdf")
    dst_path.parent.mkdir(parents=True, exist_ok=True)#Tạo thư mục cha nếu chưa tồn tại
    dst_path.write_text(text, encoding="utf-8")
    print(f"Đã ghi {len(text):,} ký tự vào {dst_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Cách dùng: python -m scripts.extract_law <file_nguồn> <file_đích.txt>")
    main(sys.argv[1], sys.argv[2])