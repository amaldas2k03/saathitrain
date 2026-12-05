from sqlalchemy.orm import Session

from app.errors import DomainError, NotFound
from app.models import QuizAttempt, QuizQuestion, User
from app.repositories import courses as repo
from app.schemas.courses import AttemptResult, QuestionResult, QuizOut, QuizQuestionOut


def _module_questions(db: Session, module_id: int) -> tuple[int, list[QuizQuestion]]:
    m = repo.get_module(db, module_id)
    if m is None:
        raise NotFound("Module not found")
    if not m.questions:
        raise DomainError("This module has no quiz")
    return m.pass_threshold, m.questions


def get_quiz(db: Session, module_id: int) -> QuizOut:
    threshold, questions = _module_questions(db, module_id)
    return QuizOut(
        module_id=module_id,
        pass_threshold=threshold,
        questions=[QuizQuestionOut.model_validate(q) for q in questions],
    )


def grade(
    questions: list[QuizQuestion], answers: dict[int, int]
) -> tuple[int, list[QuestionResult]]:
    """Unanswered questions count as wrong; answers to unknown question ids are ignored."""
    results = [
        QuestionResult(
            question_id=q.id,
            chosen=answers.get(q.id),
            correct_index=q.correct_index,
            correct=answers.get(q.id) == q.correct_index,
            explanation=q.explanation,  # type: ignore[arg-type]
        )
        for q in questions
    ]
    score = round(100 * sum(r.correct for r in results) / len(results))
    return score, results


def submit_attempt(
    db: Session, user: User, module_id: int, answers: dict[int, int]
) -> AttemptResult:
    threshold, questions = _module_questions(db, module_id)
    score, results = grade(questions, answers)
    attempt = repo.save(
        db,
        QuizAttempt(
            user_id=user.id,
            module_id=module_id,
            answers={str(k): v for k, v in answers.items()},
            score_pct=score,
            passed=score >= threshold,
        ),
    )
    return AttemptResult(
        id=attempt.id,
        module_id=module_id,
        score_pct=score,
        passed=attempt.passed,
        created_at=attempt.created_at,
        results=results,
    )
