"""Seed the database with synthetic demo data. DESTRUCTIVE: wipes all existing rows.

Usage: python seed.py
All people and content here are fictional.
"""

from sqlalchemy.orm import Session

from app.db import Base, SessionLocal
from app.models import Lesson, Module, Persona, QuizQuestion, Role, User
from app.personas import PERSONAS
from app.security import hash_password

DEMO_PASSWORD = "demo-pass-123"  # synthetic demo accounts only

MODULES = [
    {
        "slug": "foundations-of-listening",
        "title": {"en": "Foundations of Listening", "hi": "सुनने की बुनियाद"},
        "description": {
            "en": "Why listening comes before advice, and how to show you are listening.",
            "hi": "सलाह से पहले सुनना क्यों ज़रूरी है, और कैसे दिखाएँ कि आप सुन रहे हैं।",
        },
        "pass_threshold": 70,
        "lessons": [
            (
                {"en": "Listening before fixing", "hi": "ठीक करने से पहले सुनना"},
                {
                    "en": "# Listening before fixing\n\nPeople often share a problem to be "
                    "*heard*, not fixed.\n\n- Let the person finish.\n- Notice feelings, "
                    "not just facts.\n- Hold back advice until you understand.",
                    "hi": "# ठीक करने से पहले सुनना\n\nलोग अक्सर अपनी बात *सुने जाने* के "
                    "लिए कहते हैं, हल के लिए नहीं।\n\n- व्यक्ति को बात पूरी करने दें।\n"
                    "- तथ्यों के साथ भावनाओं पर भी ध्यान दें।\n- समझने से पहले सलाह न दें।",
                },
            ),
            (
                {"en": "Reflecting feelings", "hi": "भावनाओं को दोहराना"},
                {
                    "en": "# Reflecting feelings\n\nA reflection names what you heard: "
                    '"It sounds like you\'re worried about her exams."\n\nGood reflections '
                    "are short, tentative and about the person's feeling.",
                    "hi": "# भावनाओं को दोहराना\n\nरिफ्लेक्शन में आप वही कहते हैं जो आपने "
                    'सुना: "लगता है आप उसकी परीक्षा को लेकर चिंतित हैं।"\n\nअच्छे '
                    "रिफ्लेक्शन छोटे और व्यक्ति की भावना पर केंद्रित होते हैं।",
                },
            ),
        ],
        "questions": [
            (
                {
                    "en": "A client says they can't sleep. What is the best first response?",
                    "hi": "क्लाइंट कहता है कि उसे नींद नहीं आती। सबसे अच्छा पहला जवाब क्या है?",
                },
                [
                    {"en": "Suggest a sleep routine", "hi": "सोने की दिनचर्या सुझाएँ"},
                    {
                        "en": "Ask what has been on their mind at night",
                        "hi": "पूछें कि रात में उनके मन में क्या चलता है",
                    },
                    {"en": "Tell them it is normal", "hi": "कहें कि यह सामान्य है"},
                ],
                1,
                {
                    "en": "An open question invites them to share before you advise.",
                    "hi": "खुला प्रश्न सलाह से पहले उन्हें बात करने का मौका देता है।",
                },
            ),
            (
                {"en": "Which of these is a reflection?", "hi": "इनमें से रिफ्लेक्शन कौन सा है?"},
                [
                    {"en": "Why did you do that?", "hi": "आपने ऐसा क्यों किया?"},
                    {"en": "You should talk to her.", "hi": "आपको उससे बात करनी चाहिए।"},
                    {
                        "en": "It sounds like you feel alone in this.",
                        "hi": "लगता है आप इसमें अकेला महसूस कर रहे हैं।",
                    },
                ],
                2,
                {"en": "It names the feeling you heard.", "hi": "यह सुनी गई भावना को नाम देता है।"},
            ),
            (
                {"en": "Listening well mainly means…", "hi": "अच्छी तरह सुनने का मुख्य अर्थ है…"},
                [
                    {"en": "Waiting for your turn to speak", "hi": "बोलने की बारी का इंतज़ार"},
                    {"en": "Understanding the person's experience", "hi": "व्यक्ति के अनुभव को समझना"},
                    {"en": "Finding the solution quickly", "hi": "जल्दी हल ढूँढना"},
                ],
                1,
                {"en": "The aim is understanding, not speed.", "hi": "लक्ष्य समझना है, जल्दी नहीं।"},
            ),
        ],
    },
]


def reset(db: Session) -> None:
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()


def seed(db: Session) -> None:
    pw = hash_password(DEMO_PASSWORD)
    db.add(
        User(email="admin@saathi.test", full_name="Demo Admin", role=Role.admin, password_hash=pw)
    )
    sup = User(
        email="supervisor1@saathi.test",
        full_name="Meera Iyer",
        role=Role.supervisor,
        password_hash=pw,
    )
    db.add(sup)
    db.flush()
    db.add(
        User(
            email="trainee1@saathi.test",
            full_name="Ravi Kumar",
            password_hash=pw,
            supervisor_id=sup.id,
        )
    )

    for pos, m in enumerate(MODULES, start=1):
        db.add(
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
                questions=[
                    QuizQuestion(position=i, prompt=p, options=o, correct_index=c, explanation=e)
                    for i, (p, o, c, e) in enumerate(m["questions"], start=1)
                ],
            )
        )
    db.add_all(Persona(**p) for p in PERSONAS)
    db.commit()


if __name__ == "__main__":
    with SessionLocal() as session:
        reset(session)
        seed(session)
    print("Seeded. Demo accounts use the password in DEMO_PASSWORD (seed.py).")
