from app.models import QuizQuestion, Role
from app.services.quiz import grade

API = "/api/v1"


def _q(qid: int, correct: int) -> QuizQuestion:
    return QuizQuestion(
        id=qid,
        prompt={"en": "?"},
        options=[{"en": "a"}, {"en": "b"}],
        correct_index=correct,
        explanation={"en": "why"},
    )


def test_grade_counts_unanswered_as_wrong_and_ignores_unknown_ids() -> None:
    questions = [_q(1, 0), _q(2, 1), _q(3, 0)]
    score, results = grade(questions, {1: 0, 2: 0, 99: 1})
    assert score == 33
    assert [r.correct for r in results] == [True, False, False]
    assert results[2].chosen is None


def test_list_and_detail(client, make_user, module) -> None:
    _, h = make_user()
    r = client.get(f"{API}/modules", headers=h)
    assert r.status_code == 200
    [m] = r.json()
    assert m["lesson_count"] == 2 and m["question_count"] == 5
    assert m["passed"] is False and m["best_score"] is None
    assert m["title"]["hi"] == "मूल बातें"

    r = client.get(f"{API}/modules/{module.id}", headers=h)
    assert [lesson["position"] for lesson in r.json()["lessons"]] == [1, 2]

    lesson_id = r.json()["lessons"][0]["id"]
    r = client.get(f"{API}/lessons/{lesson_id}", headers=h)
    assert r.json()["body_md"]["en"] == "# Lesson 1"


def test_requires_auth_and_404s(client, make_user) -> None:
    assert client.get(f"{API}/modules").status_code == 401
    _, h = make_user()
    assert client.get(f"{API}/modules/999", headers=h).status_code == 404
    assert client.get(f"{API}/lessons/999", headers=h).status_code == 404
    assert client.get(f"{API}/modules/999/quiz", headers=h).status_code == 404


def test_quiz_hides_answers(client, make_user, module) -> None:
    _, h = make_user()
    r = client.get(f"{API}/modules/{module.id}/quiz", headers=h)
    assert r.status_code == 200
    assert len(r.json()["questions"]) == 5
    assert "correct_index" not in r.json()["questions"][0]


def test_quiz_attempt_pass_and_fail(client, make_user, module) -> None:
    _, h = make_user()
    qs = module.questions
    all_right = {q.id: q.correct_index for q in qs}
    three_right = {q.id: q.correct_index for q in qs[:3]}  # 60% == threshold
    two_right = {q.id: q.correct_index for q in qs[:2]}

    r = client.post(
        f"{API}/modules/{module.id}/quiz/attempts", headers=h, json={"answers": two_right}
    )
    assert r.status_code == 201
    assert (r.json()["score_pct"], r.json()["passed"]) == (40, False)

    r = client.post(
        f"{API}/modules/{module.id}/quiz/attempts", headers=h, json={"answers": three_right}
    )
    assert (r.json()["score_pct"], r.json()["passed"]) == (60, True)

    client.post(f"{API}/modules/{module.id}/quiz/attempts", headers=h, json={"answers": all_right})
    [m] = client.get(f"{API}/modules", headers=h).json()
    assert m["passed"] is True and m["best_score"] == 100

    attempts = client.get(f"{API}/me/quiz-attempts", headers=h).json()
    assert [a["score_pct"] for a in attempts] == [100, 60, 40]


def test_progress_is_per_user(client, make_user, module) -> None:
    _, h1 = make_user()
    _, h2 = make_user()
    answers = {q.id: q.correct_index for q in module.questions}
    client.post(f"{API}/modules/{module.id}/quiz/attempts", headers=h1, json={"answers": answers})
    assert client.get(f"{API}/modules", headers=h2).json()[0]["passed"] is False
    assert client.get(f"{API}/me/quiz-attempts", headers=h2).json() == []


def test_module_without_questions_has_no_quiz(client, make_user) -> None:
    _, admin = make_user(Role.admin)
    r = client.post(
        f"{API}/admin/modules",
        headers=admin,
        json={"slug": "empty", "title": {"en": "E"}, "description": {"en": "E"}},
    )
    _, h = make_user()
    assert client.get(f"{API}/modules/{r.json()['id']}/quiz", headers=h).status_code == 400
