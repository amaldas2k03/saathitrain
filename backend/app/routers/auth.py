from fastapi import APIRouter, status

from app.deps import DB, CurrentUser
from app.schemas.auth import LoginIn, RegisterIn, TokenOut, UserOut
from app.security import create_token
from app.services import auth as service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, db: DB) -> TokenOut:
    user = service.register(db, data)
    return TokenOut(access_token=create_token(user.id), user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: DB) -> TokenOut:
    token, user = service.login(db, data.email, data.password)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> UserOut:
    return UserOut.model_validate(user)
