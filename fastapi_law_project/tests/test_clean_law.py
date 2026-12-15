from scripts.clean_law import clean

RAW = """Điều 23. Hiệu lực của hợp đồng lao động
Hợp đồng lao động có hiệu lực kể từ ngày hai bên giao kết.
đ) Yêu cầu của người sử dụng lao động đối với người lao động, tổ chức đại
diện người lao động;
Điều 87. Thẩm quyền tuyên bố thỏa ước lao động tập thể vô hiệu Tòa án nhân dân có quyền tuyên bố.
4. Người lao động tự ý bỏ việc 05 ngày cộng dồn trong thời hạn 30 ngàyhoặc 20 ngày.
Điều 220. Hiệu lực thi hành[3]
[3] Điều 50 của Luật khác quy định như sau:
1. Luật này có hiệu lực.
"""

def test_clean():
    out = clean(RAW, join_lines=True).splitlines()
    assert "Điều 23. Hiệu lực của hợp đồng lao động" in out          # tiêu đề không bị dính
    assert any(l.endswith("tổ chức đại diện người lao động;") for l in out)  # 64.đ được nối
    assert "Tòa án nhân dân có quyền tuyên bố." in out                # Điều 87 được tách
    assert any("30 ngày hoặc 20 ngày" in l for l in out)              # 125.4 được sửa
    assert out[-1] == "Điều 220. Hiệu lực thi hành"                   # chú thích bị cắt, marker bị xoá 

def test_dieu42_and_dash():
    raw = ("2. Những trường hợp sau đây được coi là vì lý do kinh tế: Khủng hoảng hoặc suy thoái kinh tế;\n"
           "Thực hiện chính sách, pháp luật.\n"
           "3. Bộ trưởng Bộ Lao động – Thương binh và Xã hội ban hành.\n")
    out = clean(raw, join_lines=True).splitlines()
    assert out[0] == "2. Những trường hợp sau đây được coi là vì lý do kinh tế:"
    assert out[1] == "Khủng hoảng hoặc suy thoái kinh tế;"
    assert "Lao động - Thương binh" in out[3]
    assert "–" not in "\n".join(out)
    
#pytest tests/test_clean_law.py : chay 1 file test
#pytest tests/test_clean_law.py::test_clean : chay mot test trong file
#pytest -k test_clean : chay theo ten khong can duong dan