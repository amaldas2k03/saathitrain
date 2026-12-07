import json

import pytest

from app.config import settings
from app.llm.base import LLMError
from app.models import CriterionScore, LLMUsage, Role

API = "/api/v1"
CRITERIA = ["empathy", "active_listening", "open_questions", "risk_screening", "referral"]


def eval_json(cue_ids: list[str], missed: bool = False) -> str:
    return json.dumps(
        {
            "criteria": [
                {"criterion": c, "score": 4, "evidence": "", "tip": "t"} for c in CRITERIA
            ],
            "risk_cues": [
                {"cue_id": c, "surfaced_turn": 2 if missed else None, "addressed": False}
                for c in cue_ids
            ],
            "summary": "ok",
        }
    )


@pytest.fixture()
def trainee(make_user):
    return make_user()[1]


@pytest.fixture()
def session(client, trainee, personas):
    p = personas["ananya-exam-stress"]
    r = client.post(
        f"{API}/roleplay/sessions", headers=trainee, json={"persona_id": p.id, "language": "en"}
    )
    assert r.status_code == 201
    return r.json()


def test_personas_hide_hidden_fields(client, trainee, personas) -> None:
    r = client.get(f"{API}/personas", headers=trainee)
    assert len(r.json()) == 6
    first = r.json()[0]
    for hidden in ("hidden_concerns", "risk_cues", "background", "opening_line"):
        assert hidden not in first


def test_roleplay_is_trainee_only(client, make_user, personas) -> None:
    _, sup = make_user(Role.supervisor)
    assert client.get(f"{API}/personas", headers=sup).status_code == 403


def test_start_session_uses_language_opening_line(client, trainee, personas) -> None:
    p = personas["sunita-daughter-sleep"]
    r = client.post(
        f"{API}/roleplay/sessions",
        headers=trainee,
        json={"persona_id": p.id, "language": "hinglish"},
    )
    body = r.json()
    assert body["status"] == "active"
    assert body["messages"] == [
        {**body["messages"][0], "role": "client", "content": p.opening_line["hinglish"]}
    ]
    assert body["turns_left"] == settings.max_turns
    bad = {"persona_id": p.id, "language": "fr"}
    assert client.post(f"{API}/roleplay/sessions", headers=trainee, json=bad).status_code == 422
    missing = {"persona_id": 999}
    assert client.post(f"{API}/roleplay/sessions", headers=trainee, json=missing).status_code == 404


def test_send_message_gets_reply_and_logs_usage(client, trainee, session, llm, db) -> None:
    llm.responses.append("  I just feel so tired.  ")
    r = client.post(
        f"{API}/roleplay/sessions/{session['id']}/messages",
        headers=trainee,
        json={"content": "How have you been sleeping?"},
    )
    assert r.status_code == 200
    assert r.json()["role"] == "client" and r.json()["content"] == "I just feel so tired."

    sent = llm.calls[-1]
    assert sent[0].role == "system" and "Ananya" in sent[0].content
    assert sent[-1].content == "How have you been sleeping?"

    detail = client.get(f"{API}/roleplay/sessions/{session['id']}", headers=trainee).json()
    assert [m["role"] for m in detail["messages"]] == ["client", "trainee", "client"]
    assert detail["turns_left"] == settings.max_turns - 1

    [usage] = db.query(LLMUsage).all()
    assert (usage.purpose, usage.ok, usage.prompt_tokens) == ("client", True, 100)
    assert usage.session_id == session["id"]


@pytest.mark.parametrize(
    ("raw", "saved"),
    [
        (
            "Haan, kabhi aise thoughts aate hain.(There is no further response needed.)",
            "Haan, kabhi aise thoughts aate hain.",
        ),
        ("I can't sleep. [end of reply] (sighs)", "I can't sleep."),
        ("My mother (she's 70) lives alone.", "My mother (she's 70) lives alone."),
        ("(sighs)", "(sighs)"),
    ],
)
def test_client_reply_drops_trailing_notes(client, trainee, session, llm, raw, saved) -> None:
    llm.responses.append(raw)
    r = client.post(
        f"{API}/roleplay/sessions/{session['id']}/messages", headers=trainee, json={"content": "hi"}
    )
    assert r.json()["content"] == saved


def test_llm_failure_saves_nothing_but_logs(client, trainee, session, llm, db) -> None:
    llm.responses.append(LLMError("down"))
    r = client.post(
        f"{API}/roleplay/sessions/{session['id']}/messages", headers=trainee, json={"content": "hi"}
    )
    assert r.status_code == 503
    detail = client.get(f"{API}/roleplay/sessions/{session['id']}", headers=trainee).json()
    assert len(detail["messages"]) == 1
    assert db.query(LLMUsage).one().ok is False


def test_message_validation_and_ownership(client, trainee, session, make_user) -> None:
    url = f"{API}/roleplay/sessions/{session['id']}"
    too_long = {"content": "x" * (settings.max_message_chars + 1)}
    assert client.post(f"{url}/messages", headers=trainee, json=too_long).status_code == 422
    assert client.post(f"{url}/messages", headers=trainee, json={"content": ""}).status_code == 422

    _, other = make_user()
    assert client.get(url, headers=other).status_code == 404
    assert client.post(f"{url}/messages", headers=other, json={"content": "x"}).status_code == 404
    assert client.post(f"{url}/end", headers=other).status_code == 404
    assert client.get(f"{API}/roleplay/sessions", headers=other).json() == []


def test_turn_limit(client, trainee, session, monkeypatch) -> None:
    monkeypatch.setattr(settings, "max_turns", 1)
    url = f"{API}/roleplay/sessions/{session['id']}/messages"
    assert client.post(url, headers=trainee, json={"content": "a"}).status_code == 200
    r = client.post(url, headers=trainee, json={"content": "b"})
    assert r.status_code == 400 and "Turn limit" in r.json()["detail"]


def test_rate_limit_returns_429_with_retry_after(client, trainee, session, monkeypatch) -> None:
    monkeypatch.setattr(settings, "client_msgs_per_window", 2)
    url = f"{API}/roleplay/sessions/{session['id']}/messages"
    for _ in range(2):
        assert client.post(url, headers=trainee, json={"content": "a"}).status_code == 200
    r = client.post(url, headers=trainee, json={"content": "a"})
    assert r.status_code == 429
    assert 1 <= int(r.headers["Retry-After"]) <= settings.client_window_minutes * 60 + 1


def test_end_session_evaluates_and_flags(client, trainee, session, llm, db) -> None:
    url = f"{API}/roleplay/sessions/{session['id']}"
    assert client.post(f"{url}/end", headers=trainee).status_code == 400  # no trainee turn yet

    client.post(f"{url}/messages", headers=trainee, json={"content": "Tell me more."})
    llm.responses.append(eval_json(["passive-si"], missed=True))
    r = client.post(f"{url}/end", headers=trainee)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "evaluated" and body["ended_at"]
    ev = body["evaluation"]
    assert ev["flagged"] is True and ev["overall"] == 4.0
    assert len(ev["warnings"]) == 1 and "Missed risk cue" in ev["warnings"][0]
    assert {s["criterion"] for s in ev["scores"]} == set(CRITERIA)
    assert db.query(CriterionScore).count() == 5

    # Messaging / ending again is rejected.
    assert client.post(f"{url}/messages", headers=trainee, json={"content": "x"}).status_code == 409
    assert client.post(f"{url}/end", headers=trainee).status_code == 409


def test_failed_evaluation_can_be_retried(client, trainee, session, llm) -> None:
    url = f"{API}/roleplay/sessions/{session['id']}"
    client.post(f"{url}/messages", headers=trainee, json={"content": "Tell me more."})
    llm.responses += ["bad", "bad", "bad"]
    r = client.post(f"{url}/end", headers=trainee)
    assert r.status_code == 503
    assert client.get(url, headers=trainee).json()["status"] == "eval_failed"

    llm.responses.append(eval_json(["passive-si"]))
    r = client.post(f"{url}/end", headers=trainee)
    assert r.status_code == 200 and r.json()["evaluation"]["flagged"] is False


def test_evaluation_rate_limit_counts_sessions_not_retries(
    client, trainee, personas, llm, monkeypatch
) -> None:
    monkeypatch.setattr(settings, "evals_per_hour", 1)
    p = personas["imran-job-loss"]
    ids = []
    for _ in range(2):
        s = client.post(f"{API}/roleplay/sessions", headers=trainee, json={"persona_id": p.id})
        ids.append(s.json()["id"])
        client.post(
            f"{API}/roleplay/sessions/{ids[-1]}/messages", headers=trainee, json={"content": "hi"}
        )
    # One evaluation that needed a retry still counts once...
    llm.responses += ["bad", eval_json([])]
    assert client.post(f"{API}/roleplay/sessions/{ids[0]}/end", headers=trainee).status_code == 200
    # ...but a second session is over the hourly limit.
    assert client.post(f"{API}/roleplay/sessions/{ids[1]}/end", headers=trainee).status_code == 429


def test_list_my_sessions(client, trainee, session) -> None:
    r = client.get(f"{API}/roleplay/sessions", headers=trainee)
    [s] = r.json()
    assert s["id"] == session["id"] and s["persona"]["name"] == "Ananya"
