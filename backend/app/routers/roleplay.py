from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.deps import DB, require_role
from app.llm.base import LLMClient
from app.llm.factory import get_llm
from app.models import Message, Persona, Role, RoleplaySession, User
from app.repositories import roleplay as repo
from app.schemas.roleplay import (
    MessageIn,
    MessageOut,
    PersonaOut,
    SessionDetail,
    SessionIn,
    SessionSummary,
)
from app.services import roleplay as service

router = APIRouter(tags=["roleplay"])
Trainee = Annotated[User, Depends(require_role(Role.trainee))]
LLM = Annotated[LLMClient, Depends(get_llm)]


@router.get("/personas", response_model=list[PersonaOut])
def list_personas(db: DB, _: Trainee) -> list[Persona]:
    return repo.list_personas(db)


@router.post(
    "/roleplay/sessions", response_model=SessionDetail, status_code=status.HTTP_201_CREATED
)
def start_session(data: SessionIn, db: DB, user: Trainee) -> RoleplaySession:
    return service.start_session(db, user, data.persona_id, data.language)


@router.get("/roleplay/sessions", response_model=list[SessionSummary])
def my_sessions(db: DB, user: Trainee) -> list[RoleplaySession]:
    return repo.sessions_for_trainee(db, user.id)


@router.get("/roleplay/sessions/{session_id}", response_model=SessionDetail)
def get_session(session_id: int, db: DB, user: Trainee) -> RoleplaySession:
    return service.get_session(db, user, session_id)


@router.post("/roleplay/sessions/{session_id}/messages", response_model=MessageOut)
def send_message(session_id: int, data: MessageIn, db: DB, user: Trainee, llm: LLM) -> Message:
    return service.send_message(db, llm, user, session_id, data.content)


@router.post("/roleplay/sessions/{session_id}/end", response_model=SessionDetail)
def end_session(session_id: int, db: DB, user: Trainee, llm: LLM) -> RoleplaySession:
    return service.end_session(db, llm, user, session_id)
