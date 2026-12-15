import re
import sys
import unicodedata
from pathlib import Path

STRUCTURE = re.compile(
    r"^[“\"]?\s*(chương\s+(?:[ivxlc]+|\d+)|mục\s+\d+|điều\s+\d+[a-zđ]?[\.:]?"
    r"|\d+[a-zđ]?[\.\)](?:\s|$)|[a-zđ]\)(?:\s|$))",
    re.IGNORECASE,
)
# Heading đứng trơ (chưa có tiêu đề) mới được nối dòng tiếp theo
BARE_HEADING = re.compile(
    r"^[“\"]?\s*(chương\s+(?:[ivxlc]+|\d+)|mục\s+\d+|điều\s+\d+[a-zđ]?[\.:]?)\s*$",
    re.IGNORECASE,
)
PAGE_NUMBER = re.compile(r"^\s*\d{1,3}\s*$")# Dòng chỉ có 1–3 chữ số (cho phép space hai đầu) → coi là số trang PDF, xoá.
FOOTNOTE_MARK = re.compile(r"\[\d{1,3}\]")# Khớp [1], [23], [123] → marker chú thích, xoá khỏi thân.
FOOTNOTE_DEF = re.compile(r"^\[\d{1,3}\]\s+\S")# Khớp dòng bắt đầu bằng [N] theo sau là chữ (nội dung footnote thật). Dùng để phát hiện đầu khối chú thích.
INVISIBLE = dict.fromkeys([0x200B, 0x200C, 0x200D, 0xFEFF, 0x00AD])

SOURCE_FIXES = [
    ("thỏa ước lao động tập thể vô hiệu Tòa án nhân dân có quyền",
     "thỏa ước lao động tập thể vô hiệu\nTòa án nhân dân có quyền"),
    ("30 ngàyhoặc", "30 ngày hoặc"),
]

SOURCE_FIXES += [
    ("được coi là vì lý do kinh tế: Khủng hoảng hoặc suy thoái kinh tế;",
     "được coi là vì lý do kinh tế:\nKhủng hoảng hoặc suy thoái kinh tế;"),
]

DASHES = dict.fromkeys([0x2013, 0x2014, 0x2212], "-")

def apply_source_fixes(text: str) -> str:
    for wrong, right in SOURCE_FIXES:
        text = text.replace(wrong, right)
    return text

def clean(text: str, join_lines: bool) -> str:
    # Xoá ký tự vô hình TRƯỚC, rồi mới NFC
    text = text.translate(INVISIBLE).replace("\u00a0", " ")#\u00a0 là non-breaking space
    text = unicodedata.normalize("NFC", text)#NFC gộp các cặp (ký tự gốc + dấu kết hợp) thành một ký tự dựng sẵn → đồng nhất
    text = text.translate(DASHES)
    text = apply_source_fixes(text)
    print(text)

    # Cắt khối chú thích cuối văn bản, rồi xoá marker [n]
    src = text.splitlines()
    for i, l in enumerate(src):
        if FOOTNOTE_DEF.match(l.strip()):# xoá whitespace hai đầu dòng, nếu dòng bắt đầu bằng mẫu [N] chữ
            src = src[:i]# Lay phần tử từ đầu đến trước vị trí i. Nghĩa là cắt bỏ dòng i và mọi dòng sau
            break
    text = FOOTNOTE_MARK.sub("", "\n".join(src))# Noi list thanh string, xong xoa bo [N] 

    lines = []
    for raw in text.splitlines():
        line = re.sub(r"[ \t]+", " ", raw).strip()# Kết quả: gộp nhiều space/tab thành 1
        if not line or PAGE_NUMBER.match(line):
            continue
        lines.append(line)

    if not join_lines:
        return "\n".join(lines) + "\n"

    merged: list[str] = []
    for line in lines:
        if (
            merged
            and not STRUCTURE.match(line)
            and not BARE_HEADING.match(merged[-1])
            and not merged[-1].endswith((".", ";", ":", "!", "?"))
            and (line[0].islower() or line[0].isdigit())  # chỉ nối phần tiếp của câu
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


# Ký tự	Nghĩa	Ví dụ khớp
# ^ :	Bắt đầu chuỗi (anchor). Chỉ khớp nếu mẫu nằm ngay đầu dòng.	—
# [“\"] :	Character class: khớp một trong các ký tự bên trong. Ở đây là dấu ngoặc kép cong “ (U+201C) hoặc dấu ngoặc kép thẳng \" (vì " phải escape trong string thường — trong raw string vẫn cần \"? Không, trong r"..." thì \" thực ra là " — nhưng ở đây pattern dùng r"..." nên \" là dấu " thuần, OK).	“Điều 5, "Điều 5
# ? :	Lượng từ: 0 hoặc 1 lần. Nghĩa là dấu ngoặc kép là tuỳ chọn, có cũng được, không có cũng được.	Cả Điều 5 lẫn “Điều 5
# \s* :  \s = whitespace (space, tab, newline). * = 0 hoặc nhiều lần. Nghĩa là có thể có hoặc không có khoảng trắng.	 (space)
# ( :    Bắt đầu một group (nhóm). Group để gom logic | và để re biết đâu là "một khối".	—
# chương\s+ :	Chuỗi chương, sau đó \s+ = một hoặc nhiều whitespace.	Chương I, chương 2
# (?: ... | ... ) :  	Non-capturing group: giống group thường nhưng không lưu kết quả khi match. Dùng ?: để đánh dấu.	—
# [ivxlc]+ : 	Class gồm các chữ số La Mã viết thường: i, v, x, l, c. + = 1 hoặc nhiều lần. Vì có re.IGNORECASE (xem 1.4) nên khớp cả I, V, X, L, C.	IV, xii, X
# | :	OR (hoặc). Khớp bên trái hoặc bên phải. Trong raw string phải viết | vì | đã có nghĩa regex nếu không thì thành toán tử.	—
# \d+ :  	\d = chữ số (0–9). + = 1 hoặc nhiều.	1, 23, 123
# mục\s+\d+:	Chữ mục + khoảng trắng + số.	Mục 2, mục 12
# điều\s+\d+[a-zđ]?[\.:]? :  	điều + space + số + (tuỳ chọn) một chữ cái a–z hoặc đ + (tuỳ chọn) dấu . hoặc :.	Điều 5., Điều 12a:, Điều 3 (không dấu chấm)
# [a-zđ] :  	Một ký tự thường a–z hoặc chữ đ (chữ đ tiếng Việt).	a, đ, z
# [\.:] :   	Class gồm hai ký tự: dấu chấm . và dấu hai chấm :. Phải viết \. vì . không escape sẽ là "khớp mọi ký tự".	. hoặc :
# \d+[a-zđ]?[\.\)](?:\s|$) :   	Số + (tuỳ chọn chữ cái) + dấu . hoặc ) + bắt buộc sau đó là whitespace hoặc cuối dòng.	1., 12a), 5)
# \)	Dấu ) literal. Phải escape \) vì ) đóng group.	)
# (?:\s|$) :  	Non-capturing group: whitespace HOẶC cuối chuỗi. $ = anchor cuối chuỗi.	"5. " (có space) hoặc "5." (hết dòng)
# [a-zđ]\)(?:\s|$) :   	Chữ cái a–z hoặc đ + ) + (space hoặc cuối dòng).	a), đ)
# ) :    cuối	Đóng group lớn	—