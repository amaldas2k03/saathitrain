from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base
from app.errors import Conflict, NotFound
from app.models import Module, QuizQuestion
from app.repositories import courses as repo

T = TypeVar("T", bound=Base)


def _get(db: Session, model: type[T], obj_id: int) -> T:
    obj = repo.get_by_id(db, model, obj_id)
    if obj is None:
        raise NotFound(f"{model.__name__} not found")
    return obj


def _check_module(db: Session, data: BaseModel) -> None:
    module_id = getattr(data, "module_id", None)
    if module_id is not None:
        _get(db, Module, module_id)


def create(db: Session, model: type[T], data: BaseModel) -> T:
    _check_module(db, data)
    try:
        return repo.save(db, model(**data.model_dump()))
    except IntegrityError as e:
        db.rollback()
        raise Conflict(f"{model.__name__} conflicts with an existing record") from e


def update(db: Session, model: type[T], obj_id: int, data: BaseModel) -> T:
    obj = _get(db, model, obj_id)
    _check_module(db, data)
    try:
        return repo.update(db, obj, data.model_dump())
    except IntegrityError as e:
        db.rollback()
        raise Conflict(f"{model.__name__} conflicts with an existing record") from e


def delete(db: Session, model: type[T], obj_id: int) -> None:
    repo.delete(db, _get(db, model, obj_id))


def module_questions(db: Session, module_id: int) -> list[QuizQuestion]:
    return _get(db, Module, module_id).questions
