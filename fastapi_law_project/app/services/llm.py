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
        timeout=30.0,
        max_retries=2,
    )


async def chat_once(
    #Neu temperature=1 thay đổi — 3 lần cho output khác nhau: Model sample theo phân phối xác suất → đa dạng, sáng tạo.
    messages: list[dict[str, str]], temperature: float = 1.0
) -> tuple[str, dict[str, int]]:
    client = get_client()
    resp = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
    )
    usage = {
        "input_tokens": resp.usage.prompt_tokens,
        "output_tokens": resp.usage.completion_tokens,
    }
    return resp.choices[0].message.content or "", usage


async def chat_stream(
    messages: list[dict[str, str]], temperature: float = 1.0
) -> AsyncIterator[str]:
    client = get_client()
    stream = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content