from fastapi import APIRouter, status

from app.deps import DB, AdminUser
from app.models import Lesson, Module, QuizQuestion, User
from app.schemas.auth import AdminUserIn, UserOut
from app.schemas.courses import (
    LessonIn,
    LessonOut,
    ModuleIn,
    ModuleOut,
    QuestionAdminOut,
    QuestionIn,
)
from app.services import admin as service
from app.services import auth as auth_service

router = APIRouter(prefix="/admin", tags=["admin"])
CREATED = status.HTTP_201_CREATED
NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.post("/users", response_model=UserOut, status_code=CREATED)
def create_user(data: AdminUserIn, db: DB, _: AdminUser) -> User:
    return auth_service.admin_create_user(db, data)


@router.post("/modules", response_model=ModuleOut, status_code=CREATED)
def create_module(data: ModuleIn, db: DB, _: AdminUser) -> Module:
    return service.create(db, Module, data)


@router.put("/modules/{obj_id}", response_model=ModuleOut)
def update_module(obj_id: int, data: ModuleIn, db: DB, _: AdminUser) -> Module:
    return service.update(db, Module, obj_id, data)


@router.delete("/modules/{obj_id}", status_code=NO_CONTENT)
def delete_module(obj_id: int, db: DB, _: AdminUser) -> None:
    service.delete(db, Module, obj_id)


@router.post("/lessons", response_model=LessonOut, status_code=CREATED)
def create_lesson(data: LessonIn, db: DB, _: AdminUser) -> Lesson:
    return service.create(db, Lesson, data)


@router.put("/lessons/{obj_id}", response_model=LessonOut)
def update_lesson(obj_id: int, data: LessonIn, db: DB, _: AdminUser) -> Lesson:
    return service.update(db, Lesson, obj_id, data)


@router.delete("/lessons/{obj_id}", status_code=NO_CONTENT)
def delete_lesson(obj_id: int, db: DB, _: AdminUser) -> None:
    service.delete(db, Lesson, obj_id)


@router.get("/modules/{module_id}/questions", response_model=list[QuestionAdminOut])
def list_questions(module_id: int, db: DB, _: AdminUser) -> list[QuizQuestion]:
    return service.module_questions(db, module_id)


@router.post("/questions", response_model=QuestionAdminOut, status_code=CREATED)
def create_question(data: QuestionIn, db: DB, _: AdminUser) -> QuizQuestion:
    return service.create(db, QuizQuestion, data)


@router.put("/questions/{obj_id}", response_model=QuestionAdminOut)
def update_question(obj_id: int, data: QuestionIn, db: DB, _: AdminUser) -> QuizQuestion:
    return service.update(db, QuizQuestion, obj_id, data)


@router.delete("/questions/{obj_id}", status_code=NO_CONTENT)
def delete_question(obj_id: int, db: DB, _: AdminUser) -> None:
    service.delete(db, QuizQuestion, obj_id)
