from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from app.schemas.common import ORM, L10n


class LessonSummary(ORM):
    id: int
    position: int
    title: L10n


class LessonOut(LessonSummary):
    module_id: int
    body_md: L10n


class ModuleOut(ORM):
    id: int
    slug: str
    title: L10n
    description: L10n
    position: int
    pass_threshold: int


class ModuleSummary(ModuleOut):
    lesson_count: int
    question_count: int
    passed: bool
    best_score: int | None


class ModuleDetail(ModuleSummary):
    lessons: list[LessonSummary]


class QuizQuestionOut(ORM):
    id: int
    prompt: L10n
    options: list[L10n]


class QuizOut(BaseModel):
    module_id: int
    pass_threshold: int
    questions: list[QuizQuestionOut]


class AttemptIn(BaseModel):
    answers: dict[int, int] = Field(description="question_id -> chosen option index")


class QuestionResult(BaseModel):
    question_id: int
    chosen: int | None
    correct_index: int
    correct: bool
    explanation: L10n


class AttemptSummary(ORM):
    id: int
    module_id: int
    score_pct: int
    passed: bool
    created_at: datetime


class AttemptResult(AttemptSummary):
    results: list[QuestionResult]


# --- admin inputs ---


class ModuleIn(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9-]+$", max_length=80)
    title: L10n
    description: L10n
    position: int = 0
    pass_threshold: int = Field(70, ge=0, le=100)


class LessonIn(BaseModel):
    module_id: int
    position: int = 0
    title: L10n
    body_md: L10n


class QuestionIn(BaseModel):
    module_id: int
    position: int = 0
    prompt: L10n
    options: list[L10n] = Field(min_length=2, max_length=6)
    correct_index: int = Field(ge=0)
    explanation: L10n

    @model_validator(mode="after")
    def _index_in_range(self) -> "QuestionIn":
        if self.correct_index >= len(self.options):
            raise ValueError("correct_index out of range")
        return self


class QuestionAdminOut(QuizQuestionOut):
    module_id: int
    position: int
    correct_index: int
    explanation: L10n
