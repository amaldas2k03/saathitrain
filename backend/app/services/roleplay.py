import re
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.errors import Conflict, DomainError, NotFound, ServiceUnavailable
from app.llm.base import ChatMessage, LLMClient, LLMError, LLMResult
from app.llm.prompts import client_messages
from app.models import (
    CriterionScore,
    Evaluation,
    Message,
    RoleplaySession,
    SessionStatus,
    User,
)
from app.repositories import roleplay as repo
from app.services import usage
from app.services.evaluator import EvaluationFailed, evaluate

# Models sometimes append out-of-character notes, e.g. "(There is no further response needed.)"
_TRAILING_NOTE = re.compile(r"\s*(\([^()]*\)|\[[^\[\]]*\])\s*$")


def _clean_reply(text: str) -> str:
    """Strip trailing bracketed notes; keep the text if nothing spoken would remain."""
    cleaned = text.strip()
    while (m := _TRAILING_NOTE.search(cleaned)) and m.start() > 0:
        cleaned = cleaned[: m.start()].rstrip()
    return cleaned


def _owned_session(db: Session, user: User, session_id: int) -> RoleplaySession:
    s = repo.get_session(db, session_id)
    # 404 (not 403) so session ids of other trainees aren't confirmed to exist.
    if s is None or s.trainee_id != user.id:
        raise NotFound("Session not found")
    return s


def get_session(db: Session, user: User, session_id: int) -> RoleplaySession:
    return _owned_session(db, user, session_id)


def start_session(db: Session, user: User, persona_id: int, language: str) -> RoleplaySession:
    persona = repo.get_persona(db, persona_id)
    if persona is None:
        raise NotFound("Persona not found")
    s = RoleplaySession(trainee_id=user.id, persona_id=persona.id, language=language)
    # Scripted opening line: no LLM call needed to start.
    s.messages.append(Message(role="client", content=persona.opening_line[language]))
    db.add(s)
    db.commit()
    return s


def send_message(db: Session, llm: LLMClient, user: User, session_id: int, content: str) -> Message:
    s = _owned_session(db, user, session_id)
    if s.status != SessionStatus.active:
        raise Conflict("Session has ended")
    if sum(m.role == "trainee" for m in s.messages) >= settings.max_turns:
        raise DomainError(
            f"Turn limit ({settings.max_turns}) reached. End the session for feedback."
        )
    usage.check_rate_limit(
        db,
        user.id,
        "client",
        settings.client_msgs_per_window,
        timedelta(minutes=settings.client_window_minutes),
    )

    history = [(m.role, m.content) for m in s.messages] + [("trainee", content)]
    try:
        result = usage.logged_call(
            db,
            llm,
            user_id=user.id,
            session_id=s.id,
            purpose="client",
            messages=client_messages(s.persona, s.language, history),
            temperature=0.8,
        )
    except LLMError as e:
        # Nothing saved: the trainee can resend the same message.
        raise ServiceUnavailable("The practice client is unavailable. Please try again.") from e

    reply = Message(role="client", content=_clean_reply(result.text))
    s.messages += [Message(role="trainee", content=content), reply]
    db.commit()
    return reply


def end_session(db: Session, llm: LLMClient, user: User, session_id: int) -> RoleplaySession:
    """End the session and evaluate it. Calling again after a failed evaluation retries it."""
    s = _owned_session(db, user, session_id)
    if s.status == SessionStatus.evaluated:
        raise Conflict("Session already evaluated")
    transcript = [(m.role, m.content) for m in s.messages]
    if not any(role == "trainee" for role, _ in transcript):
        raise DomainError("Say something to the client before ending the session.")
    usage.check_rate_limit(
        db, user.id, "evaluator", settings.evals_per_hour, timedelta(hours=1), per_session=True
    )
    s.ended_at = s.ended_at or datetime.now(UTC)

    def call(messages: list[ChatMessage]) -> LLMResult:
        return usage.logged_call(
            db,
            llm,
            user_id=user.id,
            session_id=s.id,
            purpose="evaluator",
            messages=messages,
            temperature=0.0,
            json_mode=True,
        )

    try:
        fb = evaluate(s.persona, transcript, call)
    except (LLMError, EvaluationFailed) as e:
        s.status = SessionStatus.eval_failed
        db.commit()
        raise ServiceUnavailable("Evaluation failed. Please try ending the session again.") from e

    s.evaluation = Evaluation(
        summary=fb.output.summary,
        risk_cue_results=fb.cue_results,
        flagged=fb.flagged,
        raw_output=fb.output.model_dump(mode="json"),
        model=fb.model,
        scores=[
            CriterionScore(
                trainee_id=user.id,
                criterion=c.criterion,
                score=c.score,
                evidence=c.evidence,
                tip=c.tip,
            )
            for c in fb.output.criteria
        ],
    )
    s.status = SessionStatus.evaluated
    db.commit()
    return s
