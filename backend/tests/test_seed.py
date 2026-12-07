from datetime import UTC, datetime

from sqlalchemy import func, select

from app.models import (
    Evaluation,
    Lesson,
    Module,
    Persona,
    QuizQuestion,
    Role,
    RoleplaySession,
    User,
)
from seed import DEMO_PASSWORD, reset, seed

API = "/api/v1"


def count(db, model, *where) -> int:
    return db.scalar(select(func.count()).select_from(model).where(*where)) or 0


def test_seed_creates_required_demo_data(db) -> None:
    seed(db)
    assert count(db, Module) == 3
    assert count(db, Lesson) == 15
    assert count(db, QuizQuestion) == 30
    assert count(db, Persona) == 6
    assert count(db, User, User.role == Role.supervisor) == 2
    assert count(db, User, User.role == Role.trainee) == 10
    assert count(db, User, User.role == Role.trainee, User.supervisor_id.is_(None)) == 0
    # Fake history exists and is internally consistent.
    assert count(db, RoleplaySession) >= 20
    assert 0 < count(db, Evaluation, Evaluation.flagged) < count(db, Evaluation)
    for ev in db.scalars(select(Evaluation)):
        assert len(ev.scores) == 5
        if any(c["missed"] for c in ev.risk_cue_results):
            assert ev.flagged
    # History is in the past and each trainee's sessions are in creation order.
    now = datetime.now(UTC).replace(tzinfo=None)
    by_trainee: dict[int, list[datetime]] = {}
    for s in db.scalars(select(RoleplaySession).order_by(RoleplaySession.id)):
        assert s.ended_at is not None and s.ended_at.replace(tzinfo=None) < now
        by_trainee.setdefault(s.trainee_id, []).append(s.started_at.replace(tzinfo=None))
    assert all(times == sorted(times) for times in by_trainee.values())


def test_seed_is_repeatable(db) -> None:
    seed(db)
    first = count(db, RoleplaySession)
    reset(db)
    seed(db)
    assert count(db, RoleplaySession) == first


def test_seeded_accounts_work_end_to_end(client, db) -> None:
    seed(db)
    r = client.post(
        f"{API}/auth/login", json={"email": "supervisor1@saathi.test", "password": DEMO_PASSWORD}
    )
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    cohort = client.get(f"{API}/supervisor/trainees", headers=h).json()
    assert len(cohort) == 5
    assert all(t["sessions_evaluated"] >= 2 for t in cohort)
    assert client.get(f"{API}/supervisor/flagged-sessions", headers=h).status_code == 200
