from sqlalchemy.orm import Session

from app.errors import NotFound
from app.models import Lesson, Module, User
from app.repositories import courses as repo
from app.schemas.courses import LessonSummary, ModuleDetail, ModuleSummary


def _summary(m: Module, best: dict[int, tuple[int, bool]]) -> ModuleSummary:
    score, passed = best.get(m.id, (None, False))
    return ModuleSummary(
        id=m.id,
        slug=m.slug,
        title=m.title,  # type: ignore[arg-type]
        description=m.description,  # type: ignore[arg-type]
        position=m.position,
        pass_threshold=m.pass_threshold,
        lesson_count=len(m.lessons),
        question_count=len(m.questions),
        passed=passed,
        best_score=score,
    )


def list_modules(db: Session, user: User) -> list[ModuleSummary]:
    best = repo.best_scores(db, user.id)
    return [_summary(m, best) for m in repo.list_modules(db)]


def get_module(db: Session, user: User, module_id: int) -> ModuleDetail:
    m = repo.get_module(db, module_id)
    if m is None:
        raise NotFound("Module not found")
    summary = _summary(m, repo.best_scores(db, user.id))
    lessons = [LessonSummary.model_validate(lesson) for lesson in m.lessons]
    return ModuleDetail(**summary.model_dump(), lessons=lessons)


def get_lesson(db: Session, lesson_id: int) -> Lesson:
    lesson = repo.get_lesson(db, lesson_id)
    if lesson is None:
        raise NotFound("Lesson not found")
    return lesson
