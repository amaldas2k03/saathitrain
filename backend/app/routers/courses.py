from fastapi import APIRouter, status

from app.deps import DB, CurrentUser
from app.models import Lesson, QuizAttempt
from app.repositories import courses as repo
from app.schemas.courses import (
    AttemptIn,
    AttemptResult,
    AttemptSummary,
    LessonOut,
    ModuleDetail,
    ModuleSummary,
    QuizOut,
)
from app.services import courses as course_service
from app.services import quiz as quiz_service

router = APIRouter(tags=["courses"])


@router.get("/modules", response_model=list[ModuleSummary])
def list_modules(db: DB, user: CurrentUser) -> list[ModuleSummary]:
    return course_service.list_modules(db, user)


@router.get("/modules/{module_id}", response_model=ModuleDetail)
def get_module(module_id: int, db: DB, user: CurrentUser) -> ModuleDetail:
    return course_service.get_module(db, user, module_id)


@router.get("/lessons/{lesson_id}", response_model=LessonOut)
def get_lesson(lesson_id: int, db: DB, _: CurrentUser) -> Lesson:
    return course_service.get_lesson(db, lesson_id)


@router.get("/modules/{module_id}/quiz", response_model=QuizOut)
def get_quiz(module_id: int, db: DB, _: CurrentUser) -> QuizOut:
    return quiz_service.get_quiz(db, module_id)


@router.post(
    "/modules/{module_id}/quiz/attempts",
    response_model=AttemptResult,
    status_code=status.HTTP_201_CREATED,
)
def submit_attempt(module_id: int, data: AttemptIn, db: DB, user: CurrentUser) -> AttemptResult:
    return quiz_service.submit_attempt(db, user, module_id, data.answers)


@router.get("/me/quiz-attempts", response_model=list[AttemptSummary])
def my_attempts(db: DB, user: CurrentUser) -> list[QuizAttempt]:
    return repo.attempts_for_user(db, user.id)
