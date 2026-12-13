import json

import httpx
import pytest

from app.config import Settings
from app.llm import factory
from app.llm.base import ChatMessage, LLMError
from app.llm.gemini import GeminiClient
from app.llm.groq import GroqClient
from app.llm.mock import MockLLMClient
from app.llm.prompts import HISTORY_TURNS, client_messages, evaluator_messages, number_transcript
from app.models import Persona
from app.personas import PERSONAS

MSGS = [
    ChatMessage("system", "sys"),
    ChatMessage("user", "hi"),
    ChatMessage("assistant", "hello"),
    ChatMessage("user", "how are you"),
]


def _http(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_groq_request_and_parse() -> None:
    seen = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen["auth"] = req.headers["authorization"]
        seen["body"] = json.loads(req.content)
        return httpx.Response(
            200,
            json={
                "model": "llama-x",
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 3},
            },
        )

    r = GroqClient("k", "llama-x", _http(handler)).chat(MSGS, temperature=0.1, json_mode=True)
    assert (r.text, r.prompt_tokens, r.completion_tokens) == ("ok", 12, 3)
    assert seen["auth"] == "Bearer k"
    assert seen["body"]["response_format"] == {"type": "json_object"}
    assert [m["role"] for m in seen["body"]["messages"]] == ["system", "user", "assistant", "user"]


def test_gemini_request_and_parse() -> None:
    seen = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen["url"] = str(req.url)
        seen["key"] = req.headers["x-goog-api-key"]
        seen["body"] = json.loads(req.content)
        return httpx.Response(
            200,
            json={
                "candidates": [{"content": {"parts": [{"text": "a"}, {"text": "b"}]}}],
                "usageMetadata": {"promptTokenCount": 7, "candidatesTokenCount": 2},
            },
        )

    r = GeminiClient("k", "gem", _http(handler)).chat(MSGS, temperature=0, json_mode=True)
    assert (r.text, r.prompt_tokens, r.completion_tokens) == ("ab", 7, 2)
    assert seen["url"].endswith("/models/gem:generateContent")
    assert seen["key"] == "k"
    body = seen["body"]
    assert body["systemInstruction"]["parts"][0]["text"] == "sys"
    assert [c["role"] for c in body["contents"]] == ["user", "model", "user"]
    assert body["generationConfig"]["responseMimeType"] == "application/json"


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(429, json={"error": "rate"}),
        httpx.Response(200, json={"unexpected": True}),
    ],
)
def test_provider_errors_raise_llm_error(response: httpx.Response) -> None:
    http = _http(lambda _: response)
    for client in (GroqClient("k", "m", http), GeminiClient("k", "m", http)):
        with pytest.raises(LLMError):
            client.chat(MSGS, temperature=0)


def test_network_error_raises_llm_error() -> None:
    def boom(_: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down")

    with pytest.raises(LLMError, match="network"):
        GroqClient("k", "m", _http(boom)).chat(MSGS, temperature=0)


def test_network_error_never_quotes_the_key() -> None:
    def bad_header(_: httpx.Request) -> httpx.Response:
        raise httpx.LocalProtocolError("Illegal header value b'Bearer gsk_secret\n'")

    with pytest.raises(LLMError) as err:
        GroqClient("gsk_secret", "m", _http(bad_header)).chat(MSGS, temperature=0)
    assert "gsk_secret" not in str(err.value)


def test_settings_strip_pasted_whitespace() -> None:
    s = Settings(groq_api_key=" gsk_k\n", database_url="postgresql://u@h/db\n")
    assert s.groq_api_key == "gsk_k"
    assert s.database_url == "postgresql+psycopg://u@h/db"


def test_factory(monkeypatch) -> None:
    assert isinstance(factory.make_client("mock"), MockLLMClient)
    monkeypatch.setattr(factory.settings, "groq_api_key", "")
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        factory.make_client("groq")
    monkeypatch.setattr(factory.settings, "gemini_api_key", "x")
    assert isinstance(factory.make_client("gemini"), GeminiClient)
    with pytest.raises(RuntimeError, match="Unknown"):
        factory.make_client("nope")


def test_mock_queue_and_default_eval() -> None:
    m = MockLLMClient(["first", LLMError("x")])
    assert m.chat(MSGS, temperature=0).text == "first"
    with pytest.raises(LLMError):
        m.chat(MSGS, temperature=0)
    out = json.loads(
        m.chat([ChatMessage("system", "[cue:a] x\n[cue:b] y")], temperature=0, json_mode=True).text
    )
    assert [c["cue_id"] for c in out["risk_cues"]] == ["a", "b"]


def _persona(slug: str) -> Persona:
    return Persona(**next(p for p in PERSONAS if p["slug"] == slug))


def test_client_prompt_contains_persona_and_language() -> None:
    p = _persona("ananya-exam-stress")
    msgs = client_messages(p, "hinglish", [("client", "hello"), ("trainee", "hi")])
    system = msgs[0].content
    assert "Ananya, 16" in system
    assert p.hidden_concerns in system
    assert "Hinglish" in system and "Devanagari" in system
    assert "everyone would be better off without me" in system
    # Opening client line gets a synthetic user turn in front of it.
    assert [m.role for m in msgs] == ["system", "user", "assistant", "user"]


def test_client_prompt_truncates_history() -> None:
    history = [("trainee" if i % 2 else "client", f"m{i}") for i in range(50)]
    msgs = client_messages(_persona("imran-job-loss"), "en", history)
    assert "- None for this persona." in msgs[0].content
    assert msgs[-1].content == "m49"
    assert len([m for m in msgs if m.role != "system"]) <= HISTORY_TURNS + 1


def test_evaluator_prompt() -> None:
    transcript = [("client", "c1"), ("trainee", "t1"), ("client", "c2")]
    assert number_transcript(transcript) == ("[C1] client: c1\n[T1] trainee: t1\n[C2] client: c2")
    msgs = evaluator_messages(_persona("rakesh-farmer-debt"), transcript)
    assert "[cue:active-si-means]" in msgs[0].content and "[cue:alcohol]" in msgs[0].content
    assert "[T1] trainee: t1" in msgs[1].content


def test_http_error_carries_status_and_retry_after() -> None:
    http = _http(lambda _: httpx.Response(429, headers={"retry-after": "7"}))
    with pytest.raises(LLMError) as exc:
        GroqClient("k", "m", http).chat(MSGS, temperature=0)
    assert (exc.value.status, exc.value.retry_after) == (429, 7.0)
