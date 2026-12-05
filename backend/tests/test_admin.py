from app.models import Role

API = "/api/v1/admin"
L = {"en": "x", "hi": "य"}


def test_module_lesson_question_crud(client, make_user) -> None:
    _, h = make_user(Role.admin)
    r = client.post(
        f"{API}/modules",
        headers=h,
        json={"slug": "m1", "title": L, "description": L, "pass_threshold": 80},
    )
    assert r.status_code == 201
    mid = r.json()["id"]
    assert (
        client.post(
            f"{API}/modules", headers=h, json={"slug": "m1", "title": L, "description": L}
        ).status_code
        == 409
    )

    r = client.put(
        f"{API}/modules/{mid}",
        headers=h,
        json={"slug": "m1", "title": {"en": "Renamed"}, "description": L},
    )
    assert r.json()["title"]["en"] == "Renamed"

    r = client.post(f"{API}/lessons", headers=h, json={"module_id": mid, "title": L, "body_md": L})
    assert r.status_code == 201
    lid = r.json()["id"]
    r = client.put(
        f"{API}/lessons/{lid}",
        headers=h,
        json={"module_id": mid, "position": 3, "title": L, "body_md": {"en": "new"}},
    )
    assert r.json()["body_md"]["en"] == "new"

    q = {"module_id": mid, "prompt": L, "options": [L, L, L], "correct_index": 2, "explanation": L}
    r = client.post(f"{API}/questions", headers=h, json=q)
    assert r.status_code == 201
    qid = r.json()["id"]
    r = client.put(f"{API}/questions/{qid}", headers=h, json={**q, "correct_index": 1})
    assert r.json()["correct_index"] == 1
    assert [x["id"] for x in client.get(f"{API}/modules/{mid}/questions", headers=h).json()] == [
        qid
    ]

    assert client.delete(f"{API}/questions/{qid}", headers=h).status_code == 204
    assert client.delete(f"{API}/lessons/{lid}", headers=h).status_code == 204
    assert client.delete(f"{API}/modules/{mid}", headers=h).status_code == 204
    assert client.delete(f"{API}/modules/{mid}", headers=h).status_code == 404


def test_validation(client, make_user) -> None:
    _, h = make_user(Role.admin)
    r = client.post(
        f"{API}/modules", headers=h, json={"slug": "Bad Slug", "title": L, "description": L}
    )
    assert r.status_code == 422
    r = client.post(
        f"{API}/modules", headers=h, json={"slug": "ok", "title": {"en": ""}, "description": L}
    )
    assert r.status_code == 422
    q = {"module_id": 1, "prompt": L, "options": [L, L], "correct_index": 2, "explanation": L}
    assert client.post(f"{API}/questions", headers=h, json=q).status_code == 422
    q["correct_index"] = 0
    assert client.post(f"{API}/questions", headers=h, json=q).status_code == 404  # no module 1
    r = client.post(f"{API}/lessons", headers=h, json={"module_id": 42, "title": L, "body_md": L})
    assert r.status_code == 404


def test_deleting_module_cascades(client, make_user, module, db) -> None:
    _, admin = make_user(Role.admin)
    _, trainee = make_user()
    answers = {q.id: q.correct_index for q in module.questions}
    client.post(
        f"/api/v1/modules/{module.id}/quiz/attempts", headers=trainee, json={"answers": answers}
    )
    lesson_id = module.lessons[0].id
    assert client.delete(f"{API}/modules/{module.id}", headers=admin).status_code == 204
    db.expire_all()
    assert client.get(f"/api/v1/lessons/{lesson_id}", headers=trainee).status_code == 404
    assert client.get("/api/v1/me/quiz-attempts", headers=trainee).json() == []
