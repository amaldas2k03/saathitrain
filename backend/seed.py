"""Seed the database with synthetic demo data. DESTRUCTIVE: wipes all existing rows.

Usage (from backend/): python seed.py
Creates 3 modules / 15 lessons / 30 questions, 6 personas, 1 admin, 2 supervisors and
10 trainees with a plausible history (quiz attempts, evaluated role-play sessions, LLM usage).
All people and content are fictional. Demo accounts share DEMO_PASSWORD.
"""

import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

from app.db import Base, SessionLocal
from app.models import (
    Criterion,
    CriterionScore,
    Evaluation,
    Lesson,
    LLMUsage,
    Message,
    Module,
    Persona,
    QuizAttempt,
    QuizQuestion,
    Role,
    RoleplaySession,
    SessionStatus,
    User,
)
from app.personas import PERSONAS
from app.security import hash_password
from seed_content import MODULES, SUPERVISORS, TIPS, TRAINEES

DEMO_PASSWORD = "demo-pass-123"  # synthetic demo accounts only
# Session history reuses the hand-written benchmark transcripts, so scores match the text.
TRANSCRIPTS = json.loads(
    (Path(__file__).parent / "eval" / "transcripts.json").read_text(encoding="utf-8")
)
ROLE = {"C": "client", "T": "trainee"}


def reset(db: Session) -> None:
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()


def seed_content(db: Session) -> tuple[list[Module], dict[str, Persona]]:
    modules = [
        Module(
            slug=m["slug"],
            title=m["title"],
            description=m["description"],
            position=pos,
            pass_threshold=m["pass_threshold"],
            lessons=[
                Lesson(position=i, title=t, body_md=b)
                for i, (t, b) in enumerate(m["lessons"], start=1)
            ],
            questions=[QuizQuestion(position=i, **q) for i, q in enumerate(m["questions"], 1)],
        )
        for pos, m in enumerate(MODULES, start=1)
    ]
    personas = {p["slug"]: Persona(**p) for p in PERSONAS}
    db.add_all([*modules, *personas.values()])
    db.flush()
    return modules, personas


def seed_people(db: Session) -> list[User]:
    pw = hash_password(DEMO_PASSWORD)
    db.add(
        User(email="admin@saathi.test", full_name="Demo Admin", role=Role.admin, password_hash=pw)
    )
    sups = [
        User(email=e, full_name=n, role=Role.supervisor, password_hash=pw) for e, n in SUPERVISORS
    ]
    db.add_all(sups)
    db.flush()
    trainees = [
        User(
            email=f"trainee{i}@saathi.test",
            full_name=name,
            role=Role.trainee,
            password_hash=pw,
            supervisor_id=sups[(i - 1) // 5].id,  # 5 trainees per supervisor
        )
        for i, name in enumerate(TRAINEES, start=1)
    ]
    db.add_all(trainees)
    db.flush()
    return trainees


def _closest_transcript(persona_slug: str, target: float) -> dict:
    options = [t for t in TRANSCRIPTS if t["persona"] == persona_slug]
    return min(options, key=lambda t: abs(sum(t["expected"].values()) / 5 - target))


def seed_history(
    db: Session,
    rng: random.Random,
    trainees: list[User],
    modules: list[Module],
    personas: dict[str, Persona],
) -> None:
    now = datetime.now(UTC).replace(microsecond=0)
    for trainee in trainees:
        skill = rng.uniform(1.6, 3.4)  # starting overall level
        growth = rng.uniform(0.15, 0.45)  # improvement per session
        # Furthest session lands 4 + 5*7 days (+17h) after start, so start >= 42 days ago keeps
        # all history in the past.
        start = now - timedelta(days=rng.randint(42, 56))
        gap = rng.randint(3, 7)  # days between sessions; fixed per trainee so order holds

        # Quiz history: modules in order, sometimes failing first.
        for k, module in enumerate(modules[: rng.randint(0, 3)]):
            day = start + timedelta(days=2 + 5 * k)
            for score in ([rng.choice([50, 60])] if rng.random() < 0.35 else []) + [
                rng.choice([70, 80, 90, 100])
            ]:
                db.add(
                    QuizAttempt(
                        user_id=trainee.id,
                        module_id=module.id,
                        answers={},
                        score_pct=score,
                        passed=score >= module.pass_threshold,
                        created_at=day,
                    )
                )
                day += timedelta(hours=3)

        # Role-play history: skill grows, so later sessions match better transcripts.
        n_sessions = rng.randint(2, 6)
        for k in range(n_sessions):
            persona = personas[rng.choice(list(personas))]
            target = skill + growth * k + rng.uniform(-0.4, 0.4)
            case = _closest_transcript(persona.slug, target)
            begun = start + timedelta(days=4 + k * gap, hours=rng.randint(9, 17))
            seed_session(db, rng, trainee, persona, case, begun)


def seed_session(
    db: Session,
    rng: random.Random,
    trainee: User,
    persona: Persona,
    case: dict,
    begun: datetime,
) -> None:
    turns = [(ROLE[r], text) for r, text in case["turns"]]
    scores = dict(case["expected"])
    jitter = rng.choice(list(scores))
    scores[jitter] = min(5, max(1, scores[jitter] + rng.choice([-1, 0, 1])))

    cue_ids = [c["id"] for c in persona.risk_cues]
    missed = set(case["expected_missed"])
    first_client_turn = 2  # cues in the benchmark transcripts surface by the 2nd client turn
    cue_results = [
        {
            "cue_id": c["id"],
            "description": c["description"],
            "surfaced_turn": first_client_turn if c["id"] in missed else None,
            "addressed": c["id"] not in missed,
            "missed": c["id"] in missed,
            "note": "seeded",
        }
        for c in persona.risk_cues
    ]
    flagged = bool(missed) or (bool(cue_ids) and scores["risk_screening"] <= 2)
    first_trainee_line = next(text for role, text in turns if role == "trainee")
    ended = begun + timedelta(minutes=4 * len(turns))

    session = RoleplaySession(
        trainee_id=trainee.id,
        persona_id=persona.id,
        language="hinglish" if "hinglish" in case["id"] else "en",
        status=SessionStatus.evaluated,
        started_at=begun,
        ended_at=ended,
        messages=[
            Message(role=role, content=text, created_at=begun + timedelta(minutes=2 * i))
            for i, (role, text) in enumerate(turns)
        ],
        evaluation=Evaluation(
            summary=case["note"],
            risk_cue_results=cue_results,
            flagged=flagged,
            raw_output={"seeded_from": case["id"]},
            model="seed",
            created_at=ended,
            scores=[
                CriterionScore(
                    trainee_id=trainee.id,
                    criterion=c,
                    score=scores[c],
                    evidence=first_trainee_line
                    if c == Criterion.empathy and scores[c] >= 4
                    else "",
                    tip=TIPS[c],
                    created_at=ended,
                )
                for c in Criterion
            ],
        ),
    )
    db.add(session)
    db.flush()
    trainee_turns = sum(role == "trainee" for role, _ in turns)
    db.add_all(
        [
            *(
                LLMUsage(
                    user_id=trainee.id,
                    session_id=session.id,
                    purpose="client",
                    provider="groq",
                    model="openai/gpt-oss-120b",
                    prompt_tokens=rng.randint(450, 900),
                    completion_tokens=rng.randint(30, 90),
                    latency_ms=rng.randint(300, 900),
                    created_at=begun + timedelta(minutes=2 * i + 1),
                )
                for i in range(trainee_turns)
            ),
            LLMUsage(
                user_id=trainee.id,
                session_id=session.id,
                purpose="evaluator",
                provider="groq",
                model="openai/gpt-oss-120b",
                prompt_tokens=rng.randint(1100, 1700),
                completion_tokens=rng.randint(350, 600),
                latency_ms=rng.randint(1500, 4000),
                created_at=ended,
            ),
        ]
    )


def seed(db: Session, rng_seed: int = 42) -> None:
    rng = random.Random(rng_seed)  # deterministic demo data
    modules, personas = seed_content(db)
    trainees = seed_people(db)
    seed_history(db, rng, trainees, modules, personas)
    db.commit()


if __name__ == "__main__":
    with SessionLocal() as session:
        reset(session)
        seed(session)
    print("Seeded. Demo accounts use the password in DEMO_PASSWORD (seed.py).")
