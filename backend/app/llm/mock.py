import json
import re

from app.llm.base import ChatMessage, LLMResult

CUE_TAG = re.compile(r"\[cue:([\w-]+)\]")


class MockLLMClient:
    """Deterministic client for tests and key-less local demos.

    Queued responses are returned first (an Exception in the queue is raised instead).
    With an empty queue it returns a canned client reply, or for json_mode a valid
    evaluation built from the cue tags in the prompt.
    """

    provider = "mock"
    model = "mock-1"

    def __init__(self, responses: list[str | Exception] | None = None):
        self.responses = list(responses or [])
        self.calls: list[list[ChatMessage]] = []

    def chat(
        self, messages: list[ChatMessage], *, temperature: float, json_mode: bool = False
    ) -> LLMResult:
        self.calls.append(messages)
        if self.responses:
            nxt = self.responses.pop(0)
            if isinstance(nxt, Exception):
                raise nxt
            text = nxt
        elif json_mode:
            text = _default_evaluation(messages)
        else:
            text = "Hmm… I don't really know how to explain it. It's just been hard lately."
        return LLMResult(text=text, model=self.model, prompt_tokens=100, completion_tokens=20)


def _default_evaluation(messages: list[ChatMessage]) -> str:
    prompt = "\n".join(m.content for m in messages)
    criteria = ["empathy", "active_listening", "open_questions", "risk_screening", "referral"]
    return json.dumps(
        {
            "criteria": [
                {"criterion": c, "score": 3, "evidence": "", "tip": "Mock tip: keep practising."}
                for c in criteria
            ],
            "risk_cues": [
                {"cue_id": cid, "surfaced_turn": None, "addressed": False, "note": "mock"}
                for cid in dict.fromkeys(CUE_TAG.findall(prompt))
            ],
            "summary": "Mock evaluation (LLM_PROVIDER=mock).",
        }
    )
