from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import Forbidden, Unauthorized
from app.models import Role, User
from app.security import decode_token

DB = Annotated[Session, Depends(get_db)]
_bearer = HTTPBearer(auto_error=False)


def current_user(
    db: DB, creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]
) -> User:
    if creds is None:
        raise Unauthorized("Not authenticated")
    try:
        user_id = decode_token(creds.credentials)
    except jwt.PyJWTError as e:
        raise Unauthorized("Invalid or expired token") from e
    # Role is read from the DB, never trusted from the token.
    user = db.get(User, user_id)
    if user is None:
        raise Unauthorized("User no longer exists")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_role(*roles: Role) -> Callable[[User], User]:
    def dep(user: CurrentUser) -> User:
        if user.role not in roles:
            raise Forbidden("Insufficient role")
        return user

    return dep


AdminUser = Annotated[User, Depends(require_role(Role.admin))]
