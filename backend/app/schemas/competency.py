from datetime import date, datetime

from pydantic import BaseModel

from app.models import Criterion
from app.schemas.common import ORM
from app.schemas.roleplay import SessionDetail

# Criterion -> mean score; criteria with no data yet are omitted.
Averages = dict[Criterion, float]


class TrendPoint(BaseModel):
    session_id: int
    date: datetime
    persona: str
    scores: dict[Criterion, int]
    overall: float
    flagged: bool


class CompetencyProfile(BaseModel):
    trainee_id: int
    full_name: str
    averages: Averages
    sessions_evaluated: int
    trend: list[TrendPoint]


class TraineeRow(BaseModel):
    id: int
    full_name: str
    email: str
    modules_passed: int
    sessions_evaluated: int
    flagged_sessions: int
    averages: Averages
    last_active: datetime | None


class FlaggedSession(BaseModel):
    session_id: int
    trainee_id: int
    trainee_name: str
    persona: str
    ended_at: datetime | None
    overall: float
    missed_cues: int


class TraineeBrief(ORM):
    id: int
    full_name: str


class SupervisorSessionDetail(SessionDetail):
    trainee: TraineeBrief


class UsageRow(BaseModel):
    day: date
    provider: str
    purpose: str
    calls: int
    failures: int
    prompt_tokens: int
    completion_tokens: int
    avg_latency_ms: int
