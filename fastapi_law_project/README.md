# Legal HR Agent API

Hệ thống hỏi đáp về **Luật Lao động Việt Nam** có trích dẫn Điều/Khoản, đang được xây dựng theo từng mốc.

> Công cụ tham khảo, không thay thế tư vấn pháp lý. Dữ liệu là bản chụp tại một thời điểm (xem [data/SOURCE.md](data/SOURCE.md)).

## Giới thiệu

Mục tiêu cuối: hệ thống nhiều tác tử (Router, Retriever, Calculator, Verifier) trả lời câu hỏi luật lao động,
tính toán các khoản như trợ cấp và ngày phép, kiểm chứng câu trả lời có căn cứ, và có bộ benchmark riêng
để đo chất lượng.

Hiện tại repo gồm: khung API chat (FastAPI + PostgreSQL + xác thực API key), pipeline dữ liệu luật
(làm sạch, chia chunk theo Điều/Khoản) và truy xuất ngữ nghĩa (embedding chạy trên máy + ChromaDB)
trả về các Điều/Khoản liên quan. Endpoint `/chat` **chưa** nối LLM và RAG.

## Tiến độ

- [x] Mốc 1: FastAPI, PostgreSQL, xác thực API key, lưu lịch sử theo người dùng
- [x] Mốc 2, Chặng A: thử nghiệm LLM API qua Groq
- [x] Mốc 2, Chặng B: thu thập và làm sạch văn bản luật
- [x] Mốc 2, Chặng C: chunking theo Điều/Khoản, metadata, unit test
- [x] Mốc 2, Chặng D: embedding chạy trên máy, ChromaDB, truy xuất top-5 kèm trích dẫn
- [ ] Mốc 2, Chặng E: `ask()` trả lời có trích dẫn, nối RAG vào `/chat`
- [ ] Mốc 2, Chặng F: benchmark v1 và Recall@5 baseline

## Công nghệ (đang dùng)

Python 3.12, FastAPI, Pydantic, SQLAlchemy (async), PostgreSQL, Docker Compose, pytest.
LLM gọi qua thư viện `openai` với endpoint tương thích của Groq (đổi nhà cung cấp chỉ cần sửa `.env`).
Truy xuất: sentence-transformers (model `AITeamVN/Vietnamese_Embedding`, chạy trên máy), ChromaDB (cosine).
Các thư viện này nằm trong `requirements-dev.txt`, chưa đưa vào image Docker của API.

## Chạy nhanh (API)

1. Sao chép `.env.example` thành `.env`, đặt mật khẩu cho PostgreSQL.
2. `docker compose up -d --build`
3. Tạo API key: `docker compose exec api python -m scripts.create_api_key <user_id>`
4. Mở http://127.0.0.1:8000/docs, bấm **Authorize** và dán key.
5. Các lệnh trên chạy khung API (chưa có RAG). Phần truy xuất chạy trên máy, xem mục "Truy xuất".

## Cấu hình (`.env`)

| Biến | Ý nghĩa | Cần cho |
|---|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Tài khoản PostgreSQL | `docker compose` |
| `DATABASE_URL` | Chuỗi kết nối khi chạy `uvicorn` trực tiếp trên máy | Chạy local |
| `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` | Gọi LLM (Groq) | Các script LLM; sẽ cần cho `/chat` khi nối RAG |
| `APP_NAME` | Tên hiển thị của API | Tùy chọn |
| `EMBEDDING_MODEL` | Model embedding (mặc định `AITeamVN/Vietnamese_Embedding`) | Tạo chỉ mục và tìm kiếm |
| `INDEX_PATH` | Thư mục chỉ mục ChromaDB (mặc định `data/index/chroma`) | Tạo chỉ mục và tìm kiếm |

Không commit `.env`. Mẫu nằm ở `.env.example`.

## Endpoint

Gửi key trong header `X-API-Key`.

| Method | Đường dẫn | Mô tả | Cần key |
|---|---|---|---|
| GET | `/health` | Kiểm tra dịch vụ | Không |
| POST | `/chat` | Gửi tin nhắn, nhận phản hồi | Có |
| GET | `/history` | Lịch sử của chính người gọi | Có |

## Chạy test

Không cần Docker: test dùng SQLite trong bộ nhớ. Kích hoạt môi trường Python rồi chạy tại thư mục gốc:

```powershell
pip install -r requirements-dev.txt
pytest -v
```

Test dùng dữ liệu luật thật sẽ tự bỏ qua nếu chưa có file `data/processed/blld_clean.txt`.

## Dữ liệu luật và pipeline

Nguồn: Bộ luật Lao động, văn bản hợp nhất 125/VBHN-VPQH/2025 (bản gốc 45/2019/QH14).
Ngày tải, tình trạng luật sửa đổi và các chỉnh sửa thủ công được ghi trong [data/SOURCE.md](data/SOURCE.md).

Chạy từng bước, tại thư mục gốc:

```powershell
python -m scripts.extract_law data/raw/<file_nguon>.docx data/raw/blld_raw.txt
python -m scripts.clean_law data/raw/blld_raw.txt data/processed/blld_clean.txt
python -m scripts.check_law data/processed/blld_clean.txt 47
python -m scripts.build_chunks data/processed/blld_clean.txt data/processed/chunks.jsonl 1200 219
```

| Tham số của `build_chunks` | Ý nghĩa |
|---|---|
| tham số 1 | File văn bản đã làm sạch |
| tham số 2 | File chunk đầu ra (JSON Lines) |
| tham số 3 (`1200`) | Số ký tự tối đa mỗi chunk |
| tham số 4 (`219`) | Các Điều bỏ qua, xem mục Quyết định thiết kế |

`check_law` kiểm tra số Điều liên tục, không thiếu, không trùng.

### Cách chia chunk

- Chia theo Điều, gộp các Khoản cho đến khi gần đủ 1200 ký tự, không cắt giữa Khoản.
- Khoản quá dài được tách theo dòng (ranh giới điểm) và lặp lại câu dẫn ở mỗi phần.
- Mỗi chunk bắt đầu bằng tiêu đề "Điều N. Tên điều" và có metadata: văn bản, phiên bản, chương, mục, điều, khoản.

### Kết quả

| Chỉ số | Giá trị |
|---|---|
| Số chunk | 271 |
| Độ dài ký tự (nhỏ nhất / trung vị / lớn nhất) | 1/100/220 |
| Chunk vượt giới hạn | 0 |

## Truy xuất

```powershell
python -m scripts.build_index data/processed/chunks.jsonl
python -m scripts.search "Làm việc 3 năm rồi nghỉ việc thì được trợ cấp thôi việc thế nào?"
```

Ví dụ kết quả (top-2, điểm là độ tương đồng cosine):

| Hạng | Điểm | Trích dẫn |
|---|---|---|
| 1 | 0,700 | Điều 46, khoản 1-4 (Trợ cấp thôi việc) |
| 2 | 0,612 | Điều 47, khoản 1-4 (Trợ cấp mất việc làm) |

Embedding: `AITeamVN/Vietnamese_Embedding` (chạy trên máy, vector 1024 chiều, đã chuẩn hóa). Vector DB: ChromaDB.
Thời gian tạo chỉ mục: [điền] giây cho [điền] chunk. Chỉ mục nằm ở `data/index/` (không commit, tạo lại bằng lệnh trên).

## Quyết định thiết kế

- `user_id` được suy ra từ API key, không nhận từ client (tránh đọc lịch sử người khác).
- API key được băm SHA-256 trước khi lưu. Key sinh ngẫu nhiên đủ dài nên SHA-256 là đủ.
- Chunk theo Điều/Khoản vì luật được trích dẫn theo đơn vị này; cắt cứng theo ký tự sẽ làm mất ngữ cảnh.
- Dữ liệu là bản chụp có `version` trong metadata, để sau này nạp thêm bản mới và so sánh.
- Cấu hình LLM trung lập nhà cung cấp (`LLM_*`).
- **Điều 219 không được đưa vào index.** Điều này sửa đổi các luật khác nên parser dễ nhầm khoản trích dẫn
  thành khoản của Bộ luật Lao động. Phần sửa Luật BHXH 2014 cũng đã lỗi thời vì luật này được thay bằng
  Luật BHXH 2024 từ 01/7/2025.
- Embedding chạy trên máy (miễn phí, không giới hạn số lần gọi); tên model nằm trong `.env` để so sánh nhiều model bằng benchmark.
- Vector được chuẩn hóa và dùng khoảng cách cosine; điểm hiển thị là `1 - khoảng cách`.
- Metadata thiếu số khoản được lưu là `-1` vì ChromaDB không nhận giá trị rỗng (`None`).

## Hạn chế hiện tại

- `/chat` trả câu cố định, chưa nối LLM và RAG.
- Hệ thống chưa trả lời được về nội dung Điều 219 (loại có chủ đích, xem trên). Kế hoạch: coi các câu hỏi
  này là ngoài phạm vi và có câu kiểm thử trong benchmark.
- Câu dẫn ở cấp Điều (ví dụ Điều 3, Điều 125) chỉ nằm ở chunk đầu tiên. Hướng cải thiện: lặp lại ở mọi chunk,
  rồi đo bằng benchmark.
- Dữ liệu chỉ có Bộ luật, chưa có các nghị định hướng dẫn. Một số điều giao Chính phủ quy định chi tiết nên
  có câu hỏi chưa trả lời trọn vẹn được.
- Luật sửa đổi, bổ sung Bộ luật Lao động đang được Quốc hội xem xét, chưa có trong dữ liệu.\
- Truy xuất mới dùng vector (chưa hybrid, chưa reranker) và chưa có benchmark, nên chưa có số Recall@5.
- Chưa có ngưỡng điểm để từ chối câu hỏi ngoài phạm vi: hệ thống luôn trả về top-5 dù không liên quan.
- Câu hỏi cần ghép nhiều Điều (tham chiếu chéo) có thể thiếu Điều liên quan trong top-5, ví dụ Điều 46
  dẫn sang Điều 34 nhưng Điều 34 không xuất hiện khi hỏi về trợ cấp thôi việc.

## Cấu trúc thư mục

```
app/        API (api, core, db, models, schemas, services, rag)
scripts/    Tạo API key, thử LLM, xử lý dữ liệu luật, tạo chunk, tạo chỉ mục, tìm kiếm
tests/      pytest
data/       SOURCE.md, raw/, processed/, index/ (không commit)
docs/       Ghi chú học tập
```

## Lộ trình tiếp theo

Hàm `ask()` có trích dẫn, benchmark v1 và Recall@5 baseline, tool tính toán (MCP), LangGraph (Router, Verifier),
hybrid search và reranking, Langfuse, CI/CD, deploy.