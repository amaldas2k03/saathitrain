from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.llm.factory import get_llm
from app.llm.mock import MockLLMClient
from app.main import app
from app.models import Lesson, Module, Persona, QuizQuestion, Role, User
from app.personas import PERSONAS
from app.security import create_token, hash_password


@pytest.fixture()
def db() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    # Match Postgres FK behaviour (ON DELETE CASCADE etc).
    event.listen(engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(engine, expire_on_commit=False)
    with TestSession() as session:
        yield session
    engine.dispose()


@pytest.fixture()
def llm() -> MockLLMClient:
    """Queue responses with llm.responses.append(...) inside a test."""
    return MockLLMClient()


@pytest.fixture()
def client(db: Session, llm: MockLLMClient) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_llm] = lambda: llm
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def make_user(db: Session) -> Callable[..., tuple[User, dict[str, str]]]:
    """Create a user and return (user, auth headers)."""
    counter = iter(range(1000))

    def _make(role: Role = Role.trainee, supervisor_id: int | None = None):
        n = next(counter)
        user = User(
            email=f"{role}{n}@example.test",
            password_hash=hash_password("password123"),
            full_name=f"{role.title()} {n}",
            role=role,
            supervisor_id=supervisor_id,
        )
        db.add(user)
        db.commit()
        return user, {"Authorization": f"Bearer {create_token(user.id)}"}

    return _make


@pytest.fixture()
def module(db: Session) -> Module:
    m = Module(
        slug="basics",
        title={"en": "Basics", "hi": "मूल बातें"},
        description={"en": "Intro", "hi": ""},
        position=1,
        pass_threshold=60,
        lessons=[
            Lesson(position=i, title={"en": f"L{i}"}, body_md={"en": f"# Lesson {i}"})
            for i in (1, 2)
        ],
        questions=[
            QuizQuestion(
                position=i,
                prompt={"en": f"Q{i}"},
                options=[{"en": "a"}, {"en": "b"}, {"en": "c"}],
                correct_index=i % 3,
                explanation={"en": "because"},
            )
            for i in range(5)
        ],
    )
    db.add(m)
    db.commit()
    return m


@pytest.fixture()
def personas(db: Session) -> dict[str, Persona]:
    rows = [Persona(**p) for p in PERSONAS]
    db.add_all(rows)
    db.commit()
    return {p.slug: p for p in rows}
