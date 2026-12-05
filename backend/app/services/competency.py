"""Competency tracking: each rubric criterion is a competency; scores aggregate over sessions."""

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.errors import NotFound
from app.models import Role, RoleplaySession, User
from app.repositories import competency as repo
from app.repositories import roleplay as roleplay_repo
from app.repositories import users as users_repo
from app.schemas.competency import (
    CompetencyProfile,
    FlaggedSession,
    TraineeRow,
    TrendPoint,
    UsageRow,
)


def _scope(viewer: User) -> int | None:
    """Supervisors see their own cohort; admins see every trainee."""
    return None if viewer.role == Role.admin else viewer.id


def _check_can_view(viewer: User, trainee: User | None) -> User:
    # 404 rather than 403 so other cohorts' ids aren't confirmed.
    if (
        trainee is None
        or trainee.role != Role.trainee
        or (viewer.role != Role.admin and trainee.supervisor_id != viewer.id)
    ):
        raise NotFound("Trainee not found")
    return trainee


def _overall(s: RoleplaySession) -> float:
    assert s.evaluation is not None
    scores = [c.score for c in s.evaluation.scores]
    return round(sum(scores) / len(scores), 2)


def profile(db: Session, trainee: User) -> CompetencyProfile:
    sessions = repo.evaluated_sessions(db, trainee.id)
    trend = [
        TrendPoint(
            session_id=s.id,
            date=s.evaluation.created_at,
            persona=s.persona.name,
            scores={c.criterion: c.score for c in s.evaluation.scores},
            overall=_overall(s),
            flagged=s.evaluation.flagged,
        )
        for s in sessions
        if s.evaluation is not None
    ]
    return CompetencyProfile(
        trainee_id=trainee.id,
        full_name=trainee.full_name,
        averages=repo.average_scores(db, [trainee.id]).get(trainee.id, {}),  # type: ignore[arg-type]
        sessions_evaluated=len(trend),
        trend=trend,
    )


def trainee_profile(db: Session, viewer: User, trainee_id: int) -> CompetencyProfile:
    return profile(db, _check_can_view(viewer, users_repo.get(db, trainee_id)))


def cohort(db: Session, viewer: User) -> list[TraineeRow]:
    trainees = repo.trainees(db, _scope(viewer))
    ids = [t.id for t in trainees]
    averages = repo.average_scores(db, ids)
    stats = repo.session_stats(db, ids)
    passed = repo.modules_passed(db, ids)
    rows = []
    for t in trainees:
        n, flagged, last = stats.get(t.id, (0, 0, None))
        rows.append(
            TraineeRow(
                id=t.id,
                full_name=t.full_name,
                email=t.email,
                modules_passed=passed.get(t.id, 0),
                sessions_evaluated=n,
                flagged_sessions=flagged,
                averages=averages.get(t.id, {}),  # type: ignore[arg-type]
                last_active=last,
            )
        )
    return rows


def flagged(db: Session, viewer: User) -> list[FlaggedSession]:
    ids = [t.id for t in repo.trainees(db, _scope(viewer))]
    return [
        FlaggedSession(
            session_id=s.id,
            trainee_id=s.trainee_id,
            trainee_name=s.trainee.full_name,
            persona=s.persona.name,
            ended_at=s.ended_at,
            overall=_overall(s),
            missed_cues=sum(bool(c.get("missed")) for c in s.evaluation.risk_cue_results),
        )
        for s in repo.flagged_sessions(db, ids)
        if s.evaluation is not None
    ]


def session_for_supervisor(db: Session, viewer: User, session_id: int) -> RoleplaySession:
    s = roleplay_repo.get_session(db, session_id)
    if s is None:
        raise NotFound("Session not found")
    _check_can_view(viewer, s.trainee)
    return s


def usage(db: Session, days: int = 30) -> list[UsageRow]:
    rows = repo.usage_by_day(db, datetime.now(UTC) - timedelta(days=days))
    return [
        UsageRow(
            day=day,
            provider=provider,
            purpose=purpose,
            calls=calls,
            failures=failures,
            prompt_tokens=prompt or 0,
            completion_tokens=completion or 0,
            avg_latency_ms=round(latency or 0),
        )
        for day, provider, purpose, calls, failures, prompt, completion, latency in rows
    ]
