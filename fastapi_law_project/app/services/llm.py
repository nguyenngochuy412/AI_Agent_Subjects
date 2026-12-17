from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from app.core.config import settings


def get_client() -> AsyncOpenAI:
    if not settings.llm_api_key:
        raise RuntimeError("Thiếu LLM_API_KEY trong .env")
    if not settings.llm_model:
        raise RuntimeError("Thiếu LLM_MODEL trong .env")
    return AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        timeout=30.0, #LLM treo -> fail trong 30s, connection giai phong sau 30s tranh tinh trang treo user cho mai
        max_retries=2, #Tu dong retry 2 lan khi gap loi tam thoi
    )
    #Note: retry chỉ cho idempotent—chat.completions.create là read-only (không tạo resource) → retry an toàn. Với API tạo resource (như files.create) → không retry tự động (có thể tạo trùng).

async def chat_once(
    #Neu temperature=1 thay đổi — 3 lần cho output khác nhau: Model sample theo phân phối xác suất → đa dạng, sáng tạo.
    messages: list[dict[str, str]], temperature: float = 0.0 #messages = [{"role": "user", "content": "Hôm nay thế nào?"},{"role": "user", "content": "Xin chào"},]
) -> tuple[str, dict[str, int]]: #(reply: str, usage: dict)
    client = get_client()
    resp = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
    )
    usage = {
        "input_tokens": resp.usage.prompt_tokens,#So token dau vao, prompt_tokens: token cua messages
        "output_tokens": resp.usage.completion_tokens,#So token dau ra, completion_tokens: token cua reply
    }
    return resp.choices[0].message.content or "", usage #usage: Để tính chi phí (input_tokens × giá_input + output_tokens × giá_output), biết prompt có quá dài không


async def chat_stream( #=> AsyncGenerator
    messages: list[dict[str, str]], temperature: float = 0.0
) -> AsyncIterator[str]:
    client = get_client()
    stream = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
        stream=True,#Stream giup response tra ve tung chunk(dan dan) khong doi 1 cuc rui tra ve giup hien du lieu ra som
    )#Tra ve AsyncStream : vừa là async iterator (__anext__) vừa là async iterable (__aiter__).
    async for chunk in stream:#chunk = ChatCompletionChunk
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content