# Learning notes

## Mốc 2 - Chặng A: LLM API (Groq, thư viện openai)

### Đã làm
- Tạo `app/services/llm.py` với `chat_once` (có đo token) và `chat_stream` (stream từng đoạn).
- Cấu hình bằng biến chung `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`: dùng Groq qua endpoint
  tương thích OpenAI, đổi nhà cung cấp chỉ cần sửa `.env`.
- Bot dịch Việt <-> Anh ở terminal (`scripts/translate_bot.py`) có stream và try/except.
- Script thí nghiệm `scripts/llm_experiment.py` (temperature, token).

### Kiến thức rút ra
1. Temperature
   - 0: đầu ra ổn định, gần như lặp lại giữa các lần gọi (không đảm bảo tuyệt đối từng chữ).
   - 1.0: đầu ra đa dạng hơn, mỗi lần có thể khác cách dùng từ.
   - Dùng thấp cho tác vụ cần chính xác (trả lời luật, Router, Verifier, tính toán).
2. Token
   - Số token phụ thuộc ngôn ngữ của văn bản. Tiếng Việt tốn nhiều token hơn tiếng Anh cho cùng nghĩa.
   - Dịch Việt -> Anh: đầu vào (tiếng Việt) nhiều token, đầu ra (tiếng Anh) ít hơn.
   - Token vào gồm cả system prompt, không chỉ câu người dùng.
   - Hệ quả cho RAG tiếng Việt: đoạn luật đưa vào prompt tốn nhiều token, cần tính chi phí
     và giới hạn ngữ cảnh từ sớm (đo kỹ ở Mốc 6).
   - Số đo của tôi: câu tiếng Việt ... token vào / ... token ra; câu tiếng Anh ... / ... (điền từ lần chạy).
3. System prompt
   - Là chỉ dẫn có độ ưu tiên cao: vai trò, quy tắc, định dạng đầu ra, giới hạn phạm vi.
   - Giúp đầu ra bám sát yêu cầu hơn, nhưng không phải phép màu: model vẫn có thể sai
     hoặc bị prompt injection lấn át, nên cần Verifier và red-team.
   - Được gửi kèm mỗi lần gọi nên tốn token mỗi lần.
   - Trong RAG: quy tắc đặt ở system prompt, đoạn luật truy xuất được đặt trong lượt hỏi.
4. Stream: chữ hiện dần, cảm giác nhanh hơn, hợp với giao diện chat.
5. Xử lý lỗi: phân biệt lỗi key (Authentication), hạn mức (RateLimit), mạng (APIConnection),
   mã trạng thái khác (APIStatus). Mỗi loại cần thông báo khác nhau.
6. Bảo mật: API key chỉ nằm trong `.env`, không commit, không dán vào chat; đặt giới hạn chi tiêu.

### Lỗi đã gặp và cách xử lý
- Docker build, pip timeout khi tải gói: tăng `--default-timeout` và `--retries`, kiểm tra mạng
  trong container bằng `docker run`.
- Docker build thất bại ở gói `winloop`: gói chỉ dành cho Windows bị `pip freeze` ghi vào
  `requirements.txt`; xóa dòng đó. Bài học: không dùng `pip freeze` máy Windows cho image Linux.
- Thí nghiệm gây lỗi: sai API key -> (ghi lỗi thật và thông báo bot in ra);
  tắt mạng -> (ghi lỗi thật); chạm giới hạn của Groq -> (ghi nếu gặp).

### Câu hỏi còn lại
- (ghi những điều bạn chưa chắc để hỏi lại)