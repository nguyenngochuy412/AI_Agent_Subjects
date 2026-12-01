import asyncio

import openai

from app.services.llm import chat_once

TRANSLATE_PROMPT = "Bạn là biên dịch viên Việt-Anh. Chỉ trả về bản dịch."
ECHO_PROMPT = "Lặp lại đúng nguyên văn tin nhắn của người dùng, không thêm gì."

SAMPLES = {
    "vi": "Người lao động có quyền đơn phương chấm dứt hợp đồng lao động.",
    "en": "Employees have the right to unilaterally terminate the labor contract.",
}


async def experiment_temperature(times: int = 3) -> None:
    text = SAMPLES["vi"]
    for temperature in (0.0, 1.0):
        print(f"\n=== temperature = {temperature} ===")
        for i in range(1, times + 1):
            messages = [
                {"role": "system", "content": TRANSLATE_PROMPT},
                {"role": "user", "content": text},
            ]
            reply, usage = await chat_once(messages, temperature=temperature)
            print(f"[{i}] {reply}")
            print(
                f"    token vào={usage['input_tokens']}, "
                f"token ra={usage['output_tokens']}"
            )


async def experiment_tokens() -> None:
    print("\n=== So sánh token: tiếng Việt vs tiếng Anh ===")
    for lang, text in SAMPLES.items():
        messages = [
            {"role": "system", "content": ECHO_PROMPT},
            {"role": "user", "content": text},
        ]
        _, usage = await chat_once(messages, temperature=0.0)
        print(
            f"[{lang}] {len(text.split())} từ -> "
            f"token vào={usage['input_tokens']}, token ra={usage['output_tokens']}"
        )


async def main() -> None:
    try:
        await experiment_temperature()
        await experiment_tokens()
    except RuntimeError as e:
        print(f"[Cấu hình] {e}")
    except openai.OpenAIError as e:
        print(f"[Lỗi API] {type(e).__name__}: {e}")


if __name__ == "__main__":
    asyncio.run(main())