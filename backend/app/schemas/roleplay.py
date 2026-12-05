from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, computed_field

from app.config import settings
from app.models import Criterion, SessionStatus
from app.schemas.common import ORM, L10n

Language = Literal["en", "hinglish"]


def missed_cue_warning(cue: dict) -> str:
    return (
        f"Missed risk cue: {cue['description']} (client turn C{cue['surfaced_turn']}) was not "
        "explored. Ask directly and calmly about safety when you hear this."
    )


class PersonaOut(ORM):
    """Public persona fields only: background, hidden concerns and cues stay server-side."""

    id: int
    slug: str
    name: str
    age: int
    summary: L10n
    difficulty: int


class SessionIn(BaseModel):
    persona_id: int
    language: Language = "en"


class MessageIn(BaseModel):
    content: str = Field(min_length=1, max_length=settings.max_message_chars)


class MessageOut(ORM):
    id: int
    role: str
    content: str
    created_at: datetime


class CriterionScoreOut(ORM):
    criterion: Criterion
    score: int
    evidence: str
    tip: str


class EvaluationOut(ORM):
    summary: str
    flagged: bool
    risk_cue_results: list[dict]
    scores: list[CriterionScoreOut]
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def overall(self) -> float:
        return round(sum(s.score for s in self.scores) / len(self.scores), 2)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def warnings(self) -> list[str]:
        return [missed_cue_warning(c) for c in self.risk_cue_results if c.get("missed")]


class SessionSummary(ORM):
    id: int
    persona: PersonaOut
    language: Language
    status: SessionStatus
    started_at: datetime
    ended_at: datetime | None


class SessionDetail(SessionSummary):
    messages: list[MessageOut]
    evaluation: EvaluationOut | None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def turns_left(self) -> int:
        used = sum(m.role == "trainee" for m in self.messages)
        return max(settings.max_turns - used, 0)
