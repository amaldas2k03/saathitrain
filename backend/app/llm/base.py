from dataclasses import dataclass
from typing import Any, Literal, Protocol

import httpx


@dataclass(frozen=True)
class ChatMessage:
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMError(Exception):
    """Provider call failed (network, HTTP error, or unexpected response shape)."""


class LLMClient(Protocol):
    provider: str
    model: str

    def chat(
        self, messages: list[ChatMessage], *, temperature: float, json_mode: bool = False
    ) -> LLMResult: ...


def post_json(
    http: httpx.Client, url: str, headers: dict[str, str], body: dict[str, Any]
) -> dict[str, Any]:
    try:
        res = http.post(url, headers=headers, json=body)
    except httpx.HTTPError as e:
        raise LLMError(f"network error: {e}") from e
    if res.status_code >= 400:
        # Don't echo the body: it can contain request details. Status is enough to debug.
        raise LLMError(f"provider returned HTTP {res.status_code}")
    data: dict[str, Any] = res.json()
    return data
