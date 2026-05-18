from app.config import settings
from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class OpenAIProvider(LLMProvider):
    def __init__(self):
        import openai  # noqa: PLC0415
        self._client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        self._model = settings.llm_model or "gpt-4o"

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        converted = [{"role": m.role, "content": m.content} for m in messages]
        kwargs = dict(model=self._model, max_tokens=max_tokens, temperature=temperature, messages=converted)
        if response_format:
            kwargs["response_format"] = response_format

        resp = await self._client.chat.completions.create(**kwargs)
        choice = resp.choices[0]
        return LLMResponse(
            content=choice.message.content,
            model=resp.model,
            input_tokens=resp.usage.prompt_tokens,
            output_tokens=resp.usage.completion_tokens,
        )
