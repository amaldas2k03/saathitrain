from typing import Any

import httpx

from app.llm.base import ChatMessage, LLMError, LLMResult, post_json

URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqClient:
    """Groq via its OpenAI-compatible REST API (no SDK)."""

    provider = "groq"

    def __init__(self, api_key: str, model: str, http: httpx.Client):
        self.api_key = api_key
        self.model = model
        self.http = http

    def chat(
        self, messages: list[ChatMessage], *, temperature: float, json_mode: bool = False
    ) -> LLMResult:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        data = post_json(self.http, URL, {"Authorization": f"Bearer {self.api_key}"}, body)
        try:
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
        except (KeyError, IndexError, TypeError) as e:
            raise LLMError("unexpected Groq response shape") from e
        return LLMResult(
            text=text,
            model=data.get("model", self.model),
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
        )
