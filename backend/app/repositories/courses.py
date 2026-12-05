from typing import Any, TypeVar

from sqlalchemy import Integer, func, select
from sqlalchemy.orm import Session, selectinload

from app.db import Base
from app.models import Lesson, Module, QuizAttempt

T = TypeVar("T", bound=Base)


def list_modules(db: Session) -> list[Module]:
    stmt = (
        select(Module)
        .options(selectinload(Module.lessons), selectinload(Module.questions))
        .order_by(Module.position, Module.id)
    )
    return list(db.scalars(stmt))


def get_module(db: Session, module_id: int) -> Module | None:
    return db.get(Module, module_id)


def get_lesson(db: Session, lesson_id: int) -> Lesson | None:
    return db.get(Lesson, lesson_id)


def best_scores(db: Session, user_id: int) -> dict[int, tuple[int, bool]]:
    """module_id -> (best score, ever passed) for one user."""
    stmt = (
        select(
            QuizAttempt.module_id,
            func.max(QuizAttempt.score_pct),
            func.max(QuizAttempt.passed.cast(Integer)),
        )
        .where(QuizAttempt.user_id == user_id)
        .group_by(QuizAttempt.module_id)
    )
    return {m: (score, bool(passed)) for m, score, passed in db.execute(stmt)}


def attempts_for_user(db: Session, user_id: int) -> list[QuizAttempt]:
    stmt = select(QuizAttempt).where(QuizAttempt.user_id == user_id).order_by(QuizAttempt.id.desc())
    return list(db.scalars(stmt))


# --- generic CRUD used by admin ---


def get_by_id(db: Session, model: type[T], obj_id: int) -> T | None:
    return db.get(model, obj_id)


def save(db: Session, obj: T) -> T:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: T, data: dict[str, Any]) -> T:
    for key, value in data.items():
        setattr(obj, key, value)
    return save(db, obj)


def delete(db: Session, obj: Base) -> None:
    db.delete(obj)
    db.commit()
