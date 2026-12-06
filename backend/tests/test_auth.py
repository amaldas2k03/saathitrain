from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config import Settings, settings
from app.models import Role
from app.security import hash_password, verify_password

API = "/api/v1"


def test_password_hash_roundtrip() -> None:
    stored = hash_password("s3cret-pass")
    assert verify_password("s3cret-pass", stored)
    assert not verify_password("wrong", stored)
    assert not verify_password("x", "garbage")


def test_register_login_me(client) -> None:
    r = client.post(
        f"{API}/auth/register",
        json={"email": "Asha@Example.test", "password": "password123", "full_name": "Asha"},
    )
    assert r.status_code == 201
    assert r.json()["user"]["role"] == "trainee"
    assert r.json()["user"]["email"] == "asha@example.test"

    r = client.post(
        f"{API}/auth/login", json={"email": "asha@example.test", "password": "password123"}
    )
    assert r.status_code == 200
    token = r.json()["access_token"]

    r = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.json()["full_name"] == "Asha"


def test_register_rejects_duplicate_and_bad_input(client) -> None:
    body = {"email": "a@example.test", "password": "password123", "full_name": "A"}
    assert client.post(f"{API}/auth/register", json=body).status_code == 201
    assert client.post(f"{API}/auth/register", json=body).status_code == 409
    assert client.post(f"{API}/auth/register", json={**body, "email": "nope"}).status_code == 422
    short = {**body, "email": "b@example.test", "password": "short"}
    assert client.post(f"{API}/auth/register", json=short).status_code == 422


def test_register_cannot_choose_role(client) -> None:
    body = {"email": "x@example.test", "password": "password123", "full_name": "X", "role": "admin"}
    assert client.post(f"{API}/auth/register", json=body).json()["user"]["role"] == "trainee"


def test_login_wrong_password(client, make_user) -> None:
    user, _ = make_user()
    r = client.post(f"{API}/auth/login", json={"email": user.email, "password": "nope-nope"})
    assert r.status_code == 401


def test_me_requires_valid_token(client, make_user) -> None:
    user, _ = make_user()
    assert client.get(f"{API}/auth/me").status_code == 401
    bad = {"Authorization": "Bearer not-a-jwt"}
    assert client.get(f"{API}/auth/me", headers=bad).status_code == 401
    expired = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(UTC) - timedelta(minutes=1)},
        settings.jwt_secret,
        algorithm="HS256",
    )
    r = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401


def test_admin_creates_supervisor_and_trainee(client, make_user) -> None:
    _, admin = make_user(Role.admin)
    r = client.post(
        f"{API}/admin/users",
        headers=admin,
        json={
            "email": "s@example.test",
            "password": "password123",
            "full_name": "S",
            "role": "supervisor",
        },
    )
    assert r.status_code == 201
    sup_id = r.json()["id"]
    r = client.post(
        f"{API}/admin/users",
        headers=admin,
        json={
            "email": "t@example.test",
            "password": "password123",
            "full_name": "T",
            "supervisor_id": sup_id,
        },
    )
    assert r.json()["supervisor_id"] == sup_id
    # supervisor_id must point to a supervisor
    r = client.post(
        f"{API}/admin/users",
        headers=admin,
        json={
            "email": "u@example.test",
            "password": "password123",
            "full_name": "U",
            "supervisor_id": r.json()["id"],
        },
    )
    assert r.status_code == 404


def test_non_admin_forbidden(client, make_user) -> None:
    _, trainee = make_user()
    _, sup = make_user(Role.supervisor)
    for headers in (trainee, sup):
        r = client.post(f"{API}/admin/modules", headers=headers, json={})
        assert r.status_code == 403


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("postgres://u:p@h/db?sslmode=require", "postgresql+psycopg://u:p@h/db?sslmode=require"),
        ("postgresql://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
        ("postgresql+psycopg://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
        ("sqlite://", "sqlite://"),
    ],
)
def test_database_url_gets_psycopg_driver(given: str, expected: str) -> None:
    assert Settings(database_url=given).database_url == expected
