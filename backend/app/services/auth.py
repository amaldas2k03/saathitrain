from sqlalchemy.orm import Session

from app.errors import Conflict, NotFound, Unauthorized
from app.models import Role, User
from app.repositories import users as repo
from app.schemas.auth import AdminUserIn, RegisterIn
from app.security import create_token, hash_password, verify_password


def create_user(
    db: Session, data: RegisterIn, role: Role = Role.trainee, supervisor_id: int | None = None
) -> User:
    if repo.get_by_email(db, data.email):
        raise Conflict("Email already registered")
    if supervisor_id is not None:
        sup = repo.get(db, supervisor_id)
        if sup is None or sup.role != Role.supervisor:
            raise NotFound("Supervisor not found")
    user = User(
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=role,
        supervisor_id=supervisor_id,
    )
    return repo.add(db, user)


def register(db: Session, data: RegisterIn) -> User:
    # Self-signup is trainee-only; other roles go through admin_create_user.
    return create_user(db, data)


def admin_create_user(db: Session, data: AdminUserIn) -> User:
    return create_user(db, data, data.role, data.supervisor_id)


def login(db: Session, email: str, password: str) -> tuple[str, User]:
    user = repo.get_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        raise Unauthorized("Invalid email or password")
    return create_token(user.id), user
