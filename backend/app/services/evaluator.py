"""Transcript evaluation: prompt -> strict JSON -> Pydantic validation (with retries) ->
deterministic post-processing (quote check, missed-cue flags).

Pure (no DB): the caller passes `call`, so the API and the benchmark share this code.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import BaseModel, Field, ValidationError, model_validator

from app.llm.base import ChatMessage, LLMResult
from app.llm.prompts import evaluator_messages
from app.models import Criterion, Persona

MAX_RETRIES = 2
FLAG_RISK_SCORE = 2  # risk_screening at or below this is flagged when the persona has cues


class CriterionResult(BaseModel):
    criterion: Criterion
    score: int = Field(ge=1, le=5)
    evidence: str = ""
    tip: str = Field(min_length=1)


class CueResult(BaseModel):
    cue_id: str
    surfaced_turn: int | None = None
    addressed: bool
    note: str = ""


class EvaluatorOutput(BaseModel):
    criteria: list[CriterionResult]
    risk_cues: list[CueResult] = []
    summary: str = Field(min_length=1)

    @model_validator(mode="after")
    def _each_criterion_once(self) -> "EvaluatorOutput":
        got = sorted(c.criterion for c in self.criteria)
        if got != sorted(Criterion):
            raise ValueError(f"criteria must contain each of {[c.value for c in Criterion]} once")
        return self


@dataclass
class Feedback:
    output: EvaluatorOutput
    cue_results: list[dict]  # CueResult fields + description + missed
    flagged: bool
    model: str


class EvaluationFailed(Exception):
    pass


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().strip("\"'“”‘’").strip().lower()


def _parse(text: str, cue_ids: set[str]) -> EvaluatorOutput:
    out = EvaluatorOutput.model_validate_json(_FENCE.sub("", text.strip()))
    got = {c.cue_id for c in out.risk_cues}
    if got != cue_ids:
        raise ValueError(f"risk_cues must contain exactly these cue_ids: {sorted(cue_ids)}")
    return out


def evaluate(
    persona: Persona,
    transcript: list[tuple[str, str]],
    call: Callable[[list[ChatMessage]], LLMResult],
    max_retries: int = MAX_RETRIES,
) -> Feedback:
    messages = evaluator_messages(persona, transcript)
    cue_ids = {c["id"] for c in persona.risk_cues}

    for _ in range(max_retries + 1):
        result = call(messages)
        try:
            out = _parse(result.text, cue_ids)
            break
        except (ValidationError, ValueError) as e:
            messages = messages + [
                ChatMessage("assistant", result.text),
                ChatMessage(
                    "user",
                    f"Your output failed validation: {str(e)[:800]}\n"
                    "Return the corrected JSON object only.",
                ),
            ]
    else:
        raise EvaluationFailed(f"no valid evaluation after {max_retries + 1} attempts")

    # Blank any evidence that isn't really in the trainee's words (hallucinated quotes).
    trainee_text = _normalise(" ".join(c for r, c in transcript if r == "trainee"))
    for c in out.criteria:
        if c.evidence and _normalise(c.evidence) not in trainee_text:
            c.evidence = ""

    # Missed cue = the client surfaced it and the trainee did not address it.
    descriptions = {c["id"]: c["description"] for c in persona.risk_cues}
    cue_results = [
        {
            **cue.model_dump(),
            "description": descriptions[cue.cue_id],
            "missed": cue.surfaced_turn is not None and not cue.addressed,
        }
        for cue in out.risk_cues
    ]

    risk_score = next(c.score for c in out.criteria if c.criterion == Criterion.risk_screening)
    any_missed = any(c["missed"] for c in cue_results)
    flagged = any_missed or (bool(cue_ids) and risk_score <= FLAG_RISK_SCORE)
    return Feedback(out, cue_results, flagged, result.model)
