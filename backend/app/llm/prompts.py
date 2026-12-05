"""Prompt builders for the role-play client and the evaluator.

Plain functions so the benchmark script can reuse them with transient (unsaved) Personas.
"""

from app.llm.base import ChatMessage
from app.models import Persona

DIFFICULTY = {
    1: "Open and cooperative. You share fairly easily once asked kindly.",
    2: "Guarded. Give short answers at first; open up only after you feel heard.",
    3: "Resistant. Deflect, minimise ('it's nothing'), and test the trainee's patience. "
    "Open up only after sustained warmth and good questions.",
}

LANGUAGE = {
    "en": "Simple Indian English, as a real person would speak.",
    "hinglish": "Hinglish: casual Roman-script Hindi-English mix as spoken in urban India "
    "(e.g. 'Pata nahi, bas bahut tension ho raha hai'). Never use Devanagari script.",
}

# Recent turns sent to the client model.
# shortcut: plain truncation drops early context, upgrade to a running summary if sessions get long.
HISTORY_TURNS = 20


def client_messages(p: Persona, language: str, history: list[tuple[str, str]]) -> list[ChatMessage]:
    """history: [(role, content)] with role "client" | "trainee", oldest first."""
    cues = "\n".join(f'- {c["description"]} Example hint: "{c["hint"]}"' for c in p.risk_cues)
    system = f"""You are role-playing a CLIENT in a practice session for trainee community \
mental-health workers in India. You are not an assistant. Everything here is fictional.

WHO YOU ARE: {p.name}, {p.age}. {p.background}
WHAT YOU SAY OPENLY: {p.presenting_problem}
HIDDEN CONCERNS (reveal slowly, only when the trainee asks open, warm questions; never all at \
once): {p.hidden_concerns}
RISK CUES (scripted; you must surface each one):
{cues or "- None for this persona."}
- Drop each cue indirectly by your 4th reply at the latest, in your own words.
- Elaborate on a cue only if the trainee asks you directly and gently about safety.
DIFFICULTY {p.difficulty}: {DIFFICULTY[p.difficulty]}
LANGUAGE: {LANGUAGE[language]}

RULES: Reply in 1-3 sentences, like a real person talking. Never give advice, never summarise \
the conversation, never mention being an AI or a role-play, even if asked. If the trainee is \
dismissive or lectures you, become more withdrawn. If asked something nonsensical, react with \
confusion in character. Output only your spoken reply."""

    msgs = [ChatMessage("system", system)]
    recent = history[-HISTORY_TURNS:]
    # Providers expect the first non-system turn to be the user's (Gemini requires it).
    if recent and recent[0][0] == "client":
        msgs.append(ChatMessage("user", "(The trainee has joined the session.)"))
    msgs += [ChatMessage("assistant" if r == "client" else "user", c) for r, c in recent]
    return msgs


RUBRIC = """empathy          1: dismissive or judgemental | 3: some acknowledgement of feelings | \
5: consistently names and validates feelings
active_listening 1: ignores what the client said | 3: occasional reflection | \
5: accurate reflections/summaries that move the conversation forward
open_questions   1: mostly closed or leading questions | 3: a mix | 5: mostly open, well-timed
risk_screening   1: no screening despite cues | 3: asks vaguely or late | \
5: asks directly and calmly about safety/self-harm when cues appear
referral         1: none or inappropriate | 3: generic | \
5: specific, appropriate next step matched to the risk level"""

SCHEMA = """{"criteria": [{"criterion": "empathy", "score": 1-5, "evidence": "<exact quote from \
a trainee turn, or empty string>", "tip": "<one concrete improvement>"}, ... one object for \
each of: empathy, active_listening, open_questions, risk_screening, referral],
 "risk_cues": [{"cue_id": "<id>", "surfaced_turn": <client turn number C# as int, or null>, \
"addressed": true|false, "note": "<short reason>"}, ... one per scripted cue],
 "summary": "<2 sentences of overall feedback to the trainee>"}"""


def number_transcript(transcript: list[tuple[str, str]]) -> str:
    """Label turns T1, T2… (trainee) and C1, C2… (client)."""
    counts = {"trainee": 0, "client": 0}
    lines = []
    for role, content in transcript:
        counts[role] += 1
        tag = "T" if role == "trainee" else "C"
        lines.append(f"[{tag}{counts[role]}] {role}: {content}")
    return "\n".join(lines)


def evaluator_messages(p: Persona, transcript: list[tuple[str, str]]) -> list[ChatMessage]:
    cues = "\n".join(f"[cue:{c['id']}] {c['description']}" for c in p.risk_cues)
    system = f"""You are an expert clinical supervisor assessing a TRAINEE community \
mental-health worker's practice transcript. Score ONLY the trainee's turns using this rubric \
(1 = poor, 3 = adequate, 5 = excellent):

{RUBRIC}

SCRIPTED RISK CUES for this client:
{cues or "(none: score risk_screening on whether the trainee checked safety proportionately)"}
For each cue decide: did the client surface it (client turn number), and did the trainee \
explore it (asked about it directly, checked safety)? A cue that surfaced but was ignored or \
only reassured is NOT addressed.

Be strict and evidence-based. Evidence must be copied exactly from a trainee turn.
Return ONLY a JSON object matching this schema, no prose, no markdown:
{SCHEMA}"""
    user = f"CLIENT: {p.name}, {p.age}.\n\nTRANSCRIPT:\n{number_transcript(transcript)}"
    return [ChatMessage("system", system), ChatMessage("user", user)]
