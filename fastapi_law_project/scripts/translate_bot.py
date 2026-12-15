import asyncio

import openai

from app.services.llm import chat_stream, chat_once

SYSTEM_PROMPT = (
    "Bạn là biên dịch viên Việt-Anh. Nếu đầu vào là tiếng Anh thì dịch sang "
    "tiếng Anh, nếu là tiếng Anh thì dịch sang tiếng Việt. "
    "Chỉ trả về bản dịch với ngữ pháp ielts 8.0 dài 2 câu và rất tình cảm, không giải thích."
) #2.System prompt: sửa prompt (ví dụ thêm "dịch theo văn phong trang trọng") và so sánh.


async def translate(text: str) -> None:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": text},
    ]
    try:
        async for piece in chat_stream(messages):
            print(piece, end="", flush=True, )#Không thêm \n sau mỗi lần in, Ép đẩy buffer ra terminal ngay lập tức
        print()#Ngắt dòng sau khi toàn bộ câu trả lời đã in xong
    except RuntimeError as e:
        print(f"\n[Cấu hình] {e}")
    except openai.AuthenticationError:
        print("\n[Lỗi] API key không hợp lệ.")#ok
    except openai.RateLimitError:
        print("\n[Lỗi] Quá giới hạn hoặc hết hạn mức, kiểm tra billing.")
    except openai.APIConnectionError:
        print("\n[Lỗi] Không kết nối được tới OpenAI, kiểm tra mạng.")#ok
    except openai.APIStatusError as e:
        print(f"\n[Lỗi] API trả về mã {e.status_code}: {e.message}")


async def main() -> None:
    print("Bot dịch Việt <-> Anh (gõ q để thoát)")
    while True:
        text = (await asyncio.to_thread(input, "> ")).strip()#(input, "> ")lam chan event loop nen can chay trong thread rieng
        if text.lower() in {"q", "quit", "exit"}:
            break
        if text:
            await translate(text)


if __name__ == "__main__":
    asyncio.run(main())