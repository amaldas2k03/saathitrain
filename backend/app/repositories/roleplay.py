from datetime import datetime

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.models import LLMUsage, Persona, RoleplaySession


def list_personas(db: Session) -> list[Persona]:
    return list(db.scalars(select(Persona).order_by(Persona.difficulty, Persona.id)))


def get_persona(db: Session, persona_id: int) -> Persona | None:
    return db.get(Persona, persona_id)


def get_session(db: Session, session_id: int) -> RoleplaySession | None:
    return db.get(RoleplaySession, session_id)


def sessions_for_trainee(db: Session, trainee_id: int) -> list[RoleplaySession]:
    stmt = (
        select(RoleplaySession)
        .where(RoleplaySession.trainee_id == trainee_id)
        .order_by(RoleplaySession.id.desc())
    )
    return list(db.scalars(stmt))


def usage_in_window(
    db: Session, user_id: int, purpose: str, since: datetime, per_session: bool
) -> tuple[int, datetime | None]:
    """(count, oldest created_at) of a user's LLM calls since `since`.

    per_session counts distinct sessions, so evaluator retries don't eat the quota.
    """
    counted = func.count(distinct(LLMUsage.session_id)) if per_session else func.count()
    stmt = select(counted, func.min(LLMUsage.created_at)).where(
        LLMUsage.user_id == user_id, LLMUsage.purpose == purpose, LLMUsage.created_at >= since
    )
    count, oldest = db.execute(stmt).one()
    return count or 0, oldest
