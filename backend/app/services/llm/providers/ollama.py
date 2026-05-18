from app.config import settings
from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    def __init__(self):
        import httpx  # noqa: PLC0415
        self._http = httpx.AsyncClient(base_url=settings.ollama_base_url, timeout=120)
        self._model = settings.llm_model or "qwen2.5-coder:7b"

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        payload = {
            "model": self._model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        resp = await self._http.post("/api/chat", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return LLMResponse(
            content=data["message"]["content"],
            model=self._model,
        )
