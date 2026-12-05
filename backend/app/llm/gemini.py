from typing import Any

import httpx

from app.llm.base import ChatMessage, LLMError, LLMResult, post_json

BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiClient:
    """Gemini via the generateContent REST API (no SDK)."""

    provider = "gemini"

    def __init__(self, api_key: str, model: str, http: httpx.Client):
        self.api_key = api_key
        self.model = model
        self.http = http

    def chat(
        self, messages: list[ChatMessage], *, temperature: float, json_mode: bool = False
    ) -> LLMResult:
        system = "\n\n".join(m.content for m in messages if m.role == "system")
        body: dict[str, Any] = {
            "contents": [
                {
                    "role": "model" if m.role == "assistant" else "user",
                    "parts": [{"text": m.content}],
                }
                for m in messages
                if m.role != "system"
            ],
            "generationConfig": {"temperature": temperature},
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        if json_mode:
            body["generationConfig"]["responseMimeType"] = "application/json"

        url = f"{BASE}/{self.model}:generateContent"
        data = post_json(self.http, url, {"x-goog-api-key": self.api_key}, body)
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts)
        except (KeyError, IndexError, TypeError) as e:
            # Typically a safety block: no content in the candidate.
            raise LLMError("Gemini returned no content") from e
        usage = data.get("usageMetadata", {})
        return LLMResult(
            text=text,
            model=self.model,
            prompt_tokens=usage.get("promptTokenCount", 0),
            completion_tokens=usage.get("candidatesTokenCount", 0),
        )
