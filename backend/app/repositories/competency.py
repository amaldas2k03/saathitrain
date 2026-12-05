from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    CriterionScore,
    Evaluation,
    LLMUsage,
    QuizAttempt,
    Role,
    RoleplaySession,
    User,
)


def trainees(db: Session, supervisor_id: int | None) -> list[User]:
    """Trainees of one supervisor, or all trainees when supervisor_id is None (admin)."""
    stmt = select(User).where(User.role == Role.trainee).order_by(User.full_name)
    if supervisor_id is not None:
        stmt = stmt.where(User.supervisor_id == supervisor_id)
    return list(db.scalars(stmt))


def average_scores(db: Session, trainee_ids: list[int]) -> dict[int, dict[str, float]]:
    """trainee_id -> {criterion: mean score} over all their evaluated sessions."""
    stmt = (
        select(CriterionScore.trainee_id, CriterionScore.criterion, func.avg(CriterionScore.score))
        .where(CriterionScore.trainee_id.in_(trainee_ids))
        .group_by(CriterionScore.trainee_id, CriterionScore.criterion)
    )
    out: dict[int, dict[str, float]] = {}
    for tid, criterion, avg in db.execute(stmt):
        out.setdefault(tid, {})[criterion] = round(float(avg), 2)
    return out


def session_stats(db: Session, trainee_ids: list[int]) -> dict[int, tuple[int, int, datetime]]:
    """trainee_id -> (evaluated sessions, flagged sessions, last session start)."""
    stmt = (
        select(
            RoleplaySession.trainee_id,
            func.count(Evaluation.id),
            func.count(Evaluation.id).filter(Evaluation.flagged),
            func.max(RoleplaySession.started_at),
        )
        .outerjoin(Evaluation, Evaluation.session_id == RoleplaySession.id)
        .where(RoleplaySession.trainee_id.in_(trainee_ids))
        .group_by(RoleplaySession.trainee_id)
    )
    return {tid: (n, flagged, last) for tid, n, flagged, last in db.execute(stmt)}


def modules_passed(db: Session, trainee_ids: list[int]) -> dict[int, int]:
    stmt = (
        select(QuizAttempt.user_id, func.count(func.distinct(QuizAttempt.module_id)))
        .where(QuizAttempt.user_id.in_(trainee_ids), QuizAttempt.passed)
        .group_by(QuizAttempt.user_id)
    )
    return {uid: n for uid, n in db.execute(stmt)}


def evaluated_sessions(db: Session, trainee_id: int) -> list[RoleplaySession]:
    """A trainee's evaluated sessions, oldest first, with persona and scores loaded."""
    stmt = (
        select(RoleplaySession)
        .join(Evaluation)
        .where(RoleplaySession.trainee_id == trainee_id)
        .options(
            selectinload(RoleplaySession.persona),
            selectinload(RoleplaySession.evaluation).selectinload(Evaluation.scores),
        )
        .order_by(Evaluation.created_at, Evaluation.id)
    )
    return list(db.scalars(stmt))


def flagged_sessions(db: Session, trainee_ids: list[int]) -> list[RoleplaySession]:
    stmt = (
        select(RoleplaySession)
        .join(Evaluation)
        .where(RoleplaySession.trainee_id.in_(trainee_ids), Evaluation.flagged)
        .options(
            selectinload(RoleplaySession.persona),
            selectinload(RoleplaySession.trainee),
            selectinload(RoleplaySession.evaluation).selectinload(Evaluation.scores),
        )
        .order_by(Evaluation.created_at.desc())
    )
    return list(db.scalars(stmt))


def usage_by_day(db: Session, since: datetime) -> list[tuple]:
    day = func.date(LLMUsage.created_at)  # works on Postgres and SQLite (CAST AS DATE does not)
    stmt = (
        select(
            day.label("day"),
            LLMUsage.provider,
            LLMUsage.purpose,
            func.count(),
            func.count().filter(~LLMUsage.ok),
            func.sum(LLMUsage.prompt_tokens),
            func.sum(LLMUsage.completion_tokens),
            func.avg(LLMUsage.latency_ms),
        )
        .where(LLMUsage.created_at >= since)
        .group_by(day, LLMUsage.provider, LLMUsage.purpose)
        .order_by(day.desc(), LLMUsage.provider, LLMUsage.purpose)
    )
    return [tuple(row) for row in db.execute(stmt)]
