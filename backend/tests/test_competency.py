from datetime import UTC, datetime, timedelta

import pytest

from app.models import (
    Criterion,
    CriterionScore,
    Evaluation,
    LLMUsage,
    Message,
    QuizAttempt,
    Role,
    RoleplaySession,
    SessionStatus,
)

API = "/api/v1"


@pytest.fixture()
def world(db, make_user, personas, module):
    """Supervisor A with trainees t1 (2 sessions, 1 flagged) and t2 (none); supervisor B with t3."""
    sup_a, ha = make_user(Role.supervisor)
    sup_b, hb = make_user(Role.supervisor)
    t1, h1 = make_user(Role.trainee, sup_a.id)
    t2, h2 = make_user(Role.trainee, sup_a.id)
    t3, _ = make_user(Role.trainee, sup_b.id)
    persona = personas["priya-postpartum"]
    base = datetime(2026, 11, 1, tzinfo=UTC)

    def evaluated(trainee, scores, flagged=False, missed=0, day=0):
        s = RoleplaySession(
            trainee_id=trainee.id,
            persona_id=persona.id,
            language="en",
            status=SessionStatus.evaluated,
            started_at=base + timedelta(days=day),
            ended_at=base + timedelta(days=day, minutes=20),
            messages=[Message(role="client", content="hi"), Message(role="trainee", content="yo")],
            evaluation=Evaluation(
                summary="s",
                risk_cue_results=[
                    {
                        "cue_id": f"c{i}",
                        "missed": i < missed,
                        "description": "d",
                        "surfaced_turn": 1,
                    }
                    for i in range(2)
                ],
                flagged=flagged,
                raw_output={},
                model="m",
                created_at=base + timedelta(days=day, minutes=21),
                scores=[
                    CriterionScore(trainee_id=trainee.id, criterion=c, score=sc, tip="t")
                    for c, sc in zip(Criterion, scores, strict=True)
                ],
            ),
        )
        db.add(s)
        db.commit()
        return s

    s1 = evaluated(t1, [2, 2, 3, 1, 2], flagged=True, missed=1, day=0)
    s2 = evaluated(t1, [4, 4, 5, 3, 4], day=3)
    s3 = evaluated(t3, [5, 5, 5, 5, 5], flagged=True, missed=2, day=1)
    db.add(QuizAttempt(user_id=t1.id, module_id=module.id, answers={}, score_pct=80, passed=True))
    db.add(QuizAttempt(user_id=t1.id, module_id=module.id, answers={}, score_pct=90, passed=True))
    db.add(QuizAttempt(user_id=t2.id, module_id=module.id, answers={}, score_pct=10, passed=False))
    db.commit()
    return locals()


def test_my_competencies(client, world) -> None:
    r = client.get(f"{API}/me/competencies", headers=world["h1"])
    assert r.status_code == 200
    p = r.json()
    assert p["sessions_evaluated"] == 2
    assert p["averages"] == {
        "empathy": 3.0,
        "active_listening": 3.0,
        "open_questions": 4.0,
        "risk_screening": 2.0,
        "referral": 3.0,
    }
    assert [t["session_id"] for t in p["trend"]] == [world["s1"].id, world["s2"].id]
    assert p["trend"][0]["overall"] == 2.0 and p["trend"][0]["flagged"] is True
    assert p["trend"][1]["scores"]["open_questions"] == 5

    empty = client.get(f"{API}/me/competencies", headers=world["h2"]).json()
    assert empty["averages"] == {} and empty["trend"] == []


def test_cohort_is_scoped_to_supervisor(client, world) -> None:
    rows = client.get(f"{API}/supervisor/trainees", headers=world["ha"]).json()
    by_id = {r["id"]: r for r in rows}
    assert set(by_id) == {world["t1"].id, world["t2"].id}
    t1 = by_id[world["t1"].id]
    assert (t1["modules_passed"], t1["sessions_evaluated"], t1["flagged_sessions"]) == (1, 2, 1)
    assert t1["averages"]["open_questions"] == 4.0 and t1["last_active"]
    t2 = by_id[world["t2"].id]
    assert (t2["modules_passed"], t2["sessions_evaluated"], t2["averages"]) == (0, 0, {})
    assert t2["last_active"] is None


def test_admin_sees_all_trainees(client, world, make_user) -> None:
    _, admin = make_user(Role.admin)
    rows = client.get(f"{API}/supervisor/trainees", headers=admin).json()
    assert len(rows) == 3
    flagged = client.get(f"{API}/supervisor/flagged-sessions", headers=admin).json()
    assert len(flagged) == 2


def test_trainee_profile_access(client, world) -> None:
    url = f"{API}/supervisor/trainees/{{}}/competencies"
    r = client.get(url.format(world["t1"].id), headers=world["ha"])
    assert r.json()["full_name"] == world["t1"].full_name
    assert client.get(url.format(world["t3"].id), headers=world["ha"]).status_code == 404
    assert client.get(url.format(world["sup_b"].id), headers=world["ha"]).status_code == 404
    assert client.get(url.format(9999), headers=world["ha"]).status_code == 404
    assert client.get(url.format(world["t1"].id), headers=world["h1"]).status_code == 403


def test_flagged_sessions(client, world) -> None:
    [f] = client.get(f"{API}/supervisor/flagged-sessions", headers=world["ha"]).json()
    assert f["session_id"] == world["s1"].id
    assert (f["trainee_name"], f["persona"], f["missed_cues"]) == (
        world["t1"].full_name,
        "Priya",
        1,
    )
    assert f["overall"] == 2.0
    [f] = client.get(f"{API}/supervisor/flagged-sessions", headers=world["hb"]).json()
    assert f["missed_cues"] == 2


def test_supervisor_session_detail(client, world) -> None:
    url = f"{API}/supervisor/sessions/{{}}"
    r = client.get(url.format(world["s1"].id), headers=world["ha"])
    body = r.json()
    assert body["trainee"] == {"id": world["t1"].id, "full_name": world["t1"].full_name}
    assert [m["role"] for m in body["messages"]] == ["client", "trainee"]
    assert body["evaluation"]["flagged"] is True and len(body["evaluation"]["warnings"]) == 1
    assert client.get(url.format(world["s3"].id), headers=world["ha"]).status_code == 404
    assert client.get(url.format(9999), headers=world["ha"]).status_code == 404
    assert client.get(url.format(world["s1"].id), headers=world["h1"]).status_code == 403


def test_llm_usage_report(client, db, world, make_user) -> None:
    _, admin = make_user(Role.admin)
    uid = world["t1"].id
    now = datetime.now(UTC)
    db.add_all(
        [
            LLMUsage(
                user_id=uid,
                purpose="client",
                provider="groq",
                model="m",
                prompt_tokens=100,
                completion_tokens=10,
                latency_ms=200,
                created_at=now,
            ),
            LLMUsage(
                user_id=uid,
                purpose="client",
                provider="groq",
                model="m",
                prompt_tokens=50,
                completion_tokens=5,
                latency_ms=400,
                ok=False,
                created_at=now,
            ),
            LLMUsage(
                user_id=uid,
                purpose="evaluator",
                provider="groq",
                model="m",
                prompt_tokens=900,
                completion_tokens=300,
                latency_ms=1000,
                created_at=now,
            ),
            LLMUsage(
                user_id=uid,
                purpose="client",
                provider="groq",
                model="m",
                created_at=now - timedelta(days=60),
            ),  # outside window
        ]
    )
    db.commit()
    rows = client.get(f"{API}/admin/llm-usage", headers=admin).json()
    by_purpose = {r["purpose"]: r for r in rows}
    assert len(rows) == 2
    assert by_purpose["client"] == {
        "day": now.date().isoformat(),
        "provider": "groq",
        "purpose": "client",
        "calls": 2,
        "failures": 1,
        "prompt_tokens": 150,
        "completion_tokens": 15,
        "avg_latency_ms": 300,
    }
    assert client.get(f"{API}/admin/llm-usage", headers=world["ha"]).status_code == 403
