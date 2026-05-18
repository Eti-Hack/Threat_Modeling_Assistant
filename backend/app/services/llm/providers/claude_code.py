import asyncio
import json

from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class ClaudeCodeProvider(LLMProvider):
    """Claude Code provider via JSON IO stream (stdin → stdout JSONL).

    Sends the prompt through stdin to avoid ARG_MAX limits,
    then parses the structured JSONL output from --output-format stream-json.
    """

    async def complete(
        self, messages, max_tokens=2048, temperature=0.2, response_format=None
    ) -> LLMResponse:
        prompt = _build_prompt(messages)

        proc = await asyncio.create_subprocess_exec(
            "claude", "--print", "--verbose", "--output-format", "stream-json",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate(input=prompt.encode("utf-8"))

        if proc.returncode != 0:
            err = stderr.decode("utf-8", errors="ignore").strip()
            raise RuntimeError(f"claude CLI failed (code {proc.returncode}): {err}")

        text = _extract_result(stdout.decode("utf-8", errors="ignore"))
        return LLMResponse(content=text, model="claude-code")


def _extract_result(output: str) -> str:
    """Extract the final text from the JSONL stream events.

    Priority:
    1. Event type=result, subtype=success  → field `result`
    2. Fallback: concatenate content[].text from type=assistant events
    """
    assistant_chunks: list[str] = []

    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue

        event_type = event.get("type")

        if event_type == "result":
            if event.get("subtype") == "success":
                return event.get("result", "")
            if event.get("subtype") == "error":
                raise RuntimeError(f"Claude Code error: {event.get('error', 'unknown')}")

        if event_type == "assistant":
            msg = event.get("message", {})
            for block in msg.get("content", []):
                if block.get("type") == "text":
                    assistant_chunks.append(block["text"])

    return "".join(assistant_chunks).strip()


def _build_prompt(messages: list[LLMMessage]) -> str:
    """Concatenate messages into a single text prompt for the CLI."""
    parts = []
    for m in messages:
        if m.role == "system":
            parts.append(f"[System instructions]\n{m.content}")
        elif m.role == "user":
            parts.append(m.content)
        elif m.role == "assistant":
            parts.append(f"[Previous response]\n{m.content}")
    return "\n\n".join(parts)
