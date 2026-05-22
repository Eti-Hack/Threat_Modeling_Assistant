from app.config import settings
from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class OpenAICompatibleProvider(LLMProvider):
    """Generic OpenAI-compatible API provider (Mistral, Together, LM Studio…)."""

    def __init__(self):
        import openai  # noqa: PLC0415
        #self._client = openai.AsyncOpenAI(api_key="none", base_url=settings.llm_base_url)
        self._client = openai.AsyncOpenAI(api_key=settings.openai_api_key or "none", base_url=settings.llm_base_url)
        self._model = settings.llm_model

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        converted = [{"role": m.role, "content": m.content} for m in messages]
        resp = await self._client.chat.completions.create(
            model=self._model, max_tokens=max_tokens, temperature=temperature, messages=converted
        )
        choice = resp.choices[0]
        return LLMResponse(
            content=choice.message.content,
            model=resp.model,
            input_tokens=resp.usage.prompt_tokens,
            output_tokens=resp.usage.completion_tokens,
        )
