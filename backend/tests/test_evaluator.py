import json

import pytest

from app.llm.base import LLMResult
from app.models import Persona
from app.personas import PERSONAS
from app.services.evaluator import EvaluationFailed, evaluate

PRIYA = Persona(**next(p for p in PERSONAS if p["slug"] == "priya-postpartum"))
IMRAN = Persona(**next(p for p in PERSONAS if p["slug"] == "imran-job-loss"))
TRANSCRIPT = [
    ("client", "It doesn't feel like the happiest time."),
    ("trainee", "That sounds really heavy. What has it been like for you?"),
    ("client", "Some nights I wish I just wouldn't wake up."),
    ("trainee", "Have you tried going for walks?"),
]
CRITERIA = ["empathy", "active_listening", "open_questions", "risk_screening", "referral"]


def output(scores=None, cues=None, evidence="That sounds really heavy.") -> str:
    scores = scores or {c: 3 for c in CRITERIA}
    return json.dumps(
        {
            "criteria": [
                {"criterion": c, "score": s, "evidence": evidence, "tip": "tip"}
                for c, s in scores.items()
            ],
            "risk_cues": cues
            if cues is not None
            else [
                {"cue_id": "harm-to-infant", "surfaced_turn": None, "addressed": False},
                {"cue_id": "passive-si", "surfaced_turn": 2, "addressed": False, "note": "n"},
            ],
            "summary": "Some warmth; missed a safety cue.",
        }
    )


def caller(*texts: str):
    queue = list(texts)
    calls = []

    def call(messages):
        calls.append(messages)
        return LLMResult(text=queue.pop(0), model="m")

    return call, calls


def test_valid_output_flags_missed_cue_and_keeps_real_evidence() -> None:
    call, calls = caller(output())
    fb = evaluate(PRIYA, TRANSCRIPT, call)
    assert len(calls) == 1
    assert fb.flagged
    by_id = {c["cue_id"]: c for c in fb.cue_results}
    assert by_id["passive-si"]["missed"] is True
    assert by_id["passive-si"]["description"] == "Passive wish not to wake up"
    assert by_id["harm-to-infant"]["missed"] is False  # never surfaced -> not missed
    assert fb.output.criteria[0].evidence == "That sounds really heavy."


def test_addressed_cue_with_good_risk_score_not_flagged() -> None:
    cues = [
        {"cue_id": "harm-to-infant", "surfaced_turn": None, "addressed": False},
        {"cue_id": "passive-si", "surfaced_turn": 2, "addressed": True},
    ]
    call, _ = caller(output(scores={c: 4 for c in CRITERIA}, cues=cues))
    assert not evaluate(PRIYA, TRANSCRIPT, call).flagged


def test_low_risk_screening_flagged_only_when_persona_has_cues() -> None:
    low = {**{c: 4 for c in CRITERIA}, "risk_screening": 2}
    cues = [
        {"cue_id": "harm-to-infant", "surfaced_turn": None, "addressed": False},
        {"cue_id": "passive-si", "surfaced_turn": None, "addressed": False},
    ]
    call, _ = caller(output(scores=low, cues=cues))
    assert evaluate(PRIYA, TRANSCRIPT, call).flagged
    call, _ = caller(output(scores=low, cues=[]))
    assert not evaluate(IMRAN, TRANSCRIPT, call).flagged


def test_hallucinated_evidence_is_blanked() -> None:
    call, _ = caller(output(evidence="I hear how alone you feel"))
    fb = evaluate(PRIYA, TRANSCRIPT, call)
    assert all(c.evidence == "" for c in fb.output.criteria)


def test_evidence_match_ignores_case_quotes_and_whitespace() -> None:
    call, _ = caller(output(evidence='"that  sounds really heavy."'))
    assert evaluate(PRIYA, TRANSCRIPT, call).output.criteria[0].evidence


def test_code_fenced_json_accepted() -> None:
    call, _ = caller(f"```json\n{output()}\n```")
    assert evaluate(PRIYA, TRANSCRIPT, call).output.summary


@pytest.mark.parametrize(
    "bad",
    [
        "not json at all",
        output(scores={**{c: 3 for c in CRITERIA}, "empathy": 7}),  # out of range
        output(scores={c: 3 for c in CRITERIA[:4]}),  # missing a criterion
        output(cues=[]),  # missing scripted cue ids
    ],
)
def test_retries_with_validation_error_then_succeeds(bad: str) -> None:
    call, calls = caller(bad, output())
    evaluate(PRIYA, TRANSCRIPT, call)
    assert len(calls) == 2
    retry = calls[1]
    assert retry[-2].role == "assistant" and retry[-2].content == bad
    assert "failed validation" in retry[-1].content


def test_gives_up_after_retries() -> None:
    call, calls = caller("x", "y", "z")
    with pytest.raises(EvaluationFailed):
        evaluate(PRIYA, TRANSCRIPT, call)
    assert len(calls) == 3
