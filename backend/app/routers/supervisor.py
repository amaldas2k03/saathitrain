from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.deps import DB, AdminUser, require_role
from app.models import Role, RoleplaySession, User
from app.schemas.competency import (
    CompetencyProfile,
    FlaggedSession,
    SupervisorSessionDetail,
    TraineeRow,
    UsageRow,
)
from app.services import competency as service

router = APIRouter(tags=["competency"])
Trainee = Annotated[User, Depends(require_role(Role.trainee))]
Supervisor = Annotated[User, Depends(require_role(Role.supervisor, Role.admin))]


@router.get("/me/competencies", response_model=CompetencyProfile)
def my_competencies(db: DB, user: Trainee) -> CompetencyProfile:
    return service.profile(db, user)


@router.get("/supervisor/trainees", response_model=list[TraineeRow])
def cohort(db: DB, user: Supervisor) -> list[TraineeRow]:
    return service.cohort(db, user)


@router.get("/supervisor/trainees/{trainee_id}/competencies", response_model=CompetencyProfile)
def trainee_competencies(trainee_id: int, db: DB, user: Supervisor) -> CompetencyProfile:
    return service.trainee_profile(db, user, trainee_id)


@router.get("/supervisor/flagged-sessions", response_model=list[FlaggedSession])
def flagged_sessions(db: DB, user: Supervisor) -> list[FlaggedSession]:
    return service.flagged(db, user)


@router.get("/supervisor/sessions/{session_id}", response_model=SupervisorSessionDetail)
def session_detail(session_id: int, db: DB, user: Supervisor) -> RoleplaySession:
    return service.session_for_supervisor(db, user, session_id)


@router.get("/admin/llm-usage", response_model=list[UsageRow])
def llm_usage(db: DB, _: AdminUser, days: int = Query(30, ge=1, le=365)) -> list[UsageRow]:
    return service.usage(db, days)
