from app.config import settings
from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class AnthropicProvider(LLMProvider):
    def __init__(self):
        import anthropic  # noqa: PLC0415 — intentional local import
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._model = "claude-sonnet-4-6"

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        # Separate system message from user/assistant messages
        system = next((m.content for m in messages if m.role == "system"), "")
        user_messages = [{"role": m.role, "content": m.content} for m in messages if m.role != "system"]

        kwargs = dict(model=self._model, max_tokens=max_tokens, temperature=temperature, messages=user_messages)
        if system:
            kwargs["system"] = system

        resp = await self._client.messages.create(**kwargs)
        return LLMResponse(
            content=resp.content[0].text,
            model=resp.model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
        )
