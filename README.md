# SaathiTrain

**A training and skill-tracking platform for community mental-health workers.** Trainees take
short bilingual lessons, pass quizzes, and practise counselling conversations with an AI
role-play client. An AI evaluator scores each conversation against a rubric, and supervisors
track every trainee's competencies over time.

> ⚠️ **Disclaimer.** SaathiTrain is a portfolio project and a **training simulator, not a
> clinical tool**. It must not be used with real clients or for real assessment. All people,
> personas, transcripts and records in this repository are fictional. If you or someone you
> know needs help in India, call **Tele-MANAS 14416** or **112** in an emergency.

## The problem

Programmes that train community health workers as first-line mental-health support (such as
Wysa for Impact's BHA Fellows programme, which inspired this project) need lots of
*practice*, not just theory. Role-plays with peers are hard to schedule, rarely in the
worker's own language mix, and leave supervisors with little visibility into who is
improving and who is missing risk cues. SaathiTrain explores what a lightweight, free-tier,
bilingual practice loop could look like:

1. **Learn**: micro-lessons in English and Hindi, readable offline once opened.
2. **Check**: auto-graded quizzes with a pass mark per module.
3. **Practise**: talk to a scripted AI client (in English or Hinglish) who has hidden
   concerns and **scripted risk cues** to notice.
4. **Get feedback**: a separate AI evaluator scores empathy, active listening, open
   questions, risk screening and referral (1–5) with evidence and tips, and explicitly
   flags any risk cue the trainee missed.
5. **Supervise**: cohort table, per-trainee competency radar and trend, and a queue of
   flagged sessions with transcripts.

## Screenshots

Add images to [`docs/screenshots/`](docs/screenshots/) and they render here:

| Practice chat | Feedback with missed-cue warning | Supervisor dashboard |
|---|---|---|
| ![Practice](docs/screenshots/practice.png) | ![Feedback](docs/screenshots/feedback.png) | ![Dashboard](docs/screenshots/dashboard.png) |

## Architecture

```mermaid
flowchart LR
  subgraph Browser["Browser (PWA)"]
    UI["Next.js App Router<br/>next-intl EN/HI"]
    SW["Service worker<br/>offline lessons"]
  end
  subgraph API["FastAPI (Render)"]
    R["Routers"] --> S["Services"] --> Repo["Repositories"]
    S --> RL["Rate limit + usage log"]
    S --> LLM["LLMClient"]
  end
  DB[("PostgreSQL<br/>(Neon)")]
  UI -- "JWT (Bearer)" --> R
  SW -. "caches course GETs" .- UI
  Repo --> DB
  RL --> DB
  LLM --> Groq["Groq"]
  LLM --> Gemini["Gemini"]
  LLM --> Mock["MockLLMClient<br/>(tests, no key)"]
```

**Role-play and evaluation flow**

```mermaid
sequenceDiagram
  participant T as Trainee
  participant API
  participant C as Client LLM (persona)
  participant E as Evaluator LLM
  T->>API: start session (persona, English/Hinglish)
  API-->>T: scripted opening line (no LLM call)
  loop each turn (rate-limited, max 40)
    T->>API: message
    API->>C: persona prompt + recent history
    C-->>API: in-character reply
    API-->>T: reply (usage logged)
  end
  T->>API: end session
  API->>E: rubric + scripted cues + numbered transcript (JSON mode)
  E-->>API: JSON scores
  Note over API: Pydantic validation, retry with the error (max 2),<br/>blank quotes not in the transcript, flag missed cues in code
  API-->>T: feedback + missed-cue warnings
```

### Design notes

- **Provider-agnostic LLM layer.** `LLMClient` is a small protocol. Groq and Gemini are
  called over plain REST (no SDKs), and `MockLLMClient` makes the app and tests run with no key.
- **The evaluator is not trusted blindly.** Output must validate against a strict Pydantic
  schema (each criterion exactly once, scores 1–5, every scripted cue accounted for). On
  failure, the validation error is sent back for up to 2 retries. Evidence quotes that do not
  appear in the trainee's actual words are blanked. "Missed cue" and "flagged" are computed
  deterministically from the validated JSON, not left to the model.
- **Competencies = rubric criteria.** Every evaluation writes one row per criterion, so
  averages and trends are plain SQL aggregates with no stored rollups.
- **Rate limiting with no Redis.** Sliding windows are counted from the `llm_usage` table that
  also powers the token/latency report (429 + `Retry-After`). Evaluation limits count
  *sessions*, so retries don't eat a trainee's quota.
- **Offline lessons.** A hand-written service worker serves course pages and course API reads
  network-first with a cache fallback. Role-play, quizzes and supervisor data are never
  cached, and the course cache is cleared on logout.
- **Bilingual by design.** Content is stored as `{"en", "hi"}` JSON. The UI language is a
  client-side preference (no `/en` `/hi` routes), so URLs and the offline cache stay the same.
  A unit test keeps the Hindi catalogue in sync with the English keys and placeholders.

## Evaluator benchmark

[`backend/eval/`](backend/eval/) has 20 hand-written transcripts across all six personas,
from excellent to dismissive, with expected rubric scores and expected missed cues.
`python -m eval.run_benchmark --provider groq` reports agreement between the LLM and the
expected scores.

Results with **Groq `openai/gpt-oss-120b`**, temperature 0 ([full report](backend/eval/results.md)):

| Criterion | Exact | Within ±1 | MAE | Weighted κ |
|---|---|---|---|---|
| Empathy | 65% | 100% | 0.35 | 0.92 |
| Active listening | 50% | 95% | 0.55 | 0.85 |
| Open questions | 50% | 90% | 0.60 | 0.79 |
| Risk screening | 65% | 85% | 0.60 | 0.74 |
| Referral | 60% | 100% | 0.40 | 0.93 |
| **Overall** | **58%** | **94%** | **0.50** | **0.85** |

**Missed-risk-cue detection:** recall **100%** (11/11), precision **79%**.

What the numbers say:

- The evaluator almost never misses a missed cue, which is the failure that matters most for
  a safety-focused trainer. Its false alarms are concentrated in **risk to a third party**
  (a mother describing cuts on her daughter's arm): the model tends not to credit a trainee
  for exploring someone else's risk.
- An attempt to fix that in the rubric wording made things worse (κ 0.80, and the false
  alarms remained), so it was reverted. See
  [the experiment write-up](backend/eval/results_experiment_third_party_rubric.md). Fixing it
  properly needs more labelled examples, not more prompt tuning on the same 20.
- It is slightly generous to good-but-imperfect trainees on empathy and listening.
- n = 20 and the expected scores come from one rater, so treat these as a sanity check, not
  a validation study.

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 16 (App Router) · TypeScript · Tailwind 4 · next-intl · react-markdown · hand-rolled SVG charts · PWA |
| Backend | FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · PyJWT · stdlib scrypt hashing · httpx |
| Data | PostgreSQL 16 (Docker locally, Neon in production) |
| LLMs | Groq (default) or Gemini, via env var; Mock for tests |
| Quality | pytest (99% coverage) · Vitest · ruff · mypy · ESLint · tsc · GitHub Actions |
| Deploy | Render (API, `render.yaml`) · Vercel (frontend), all on free tiers |

## Running locally

Prerequisites: Python 3.11+, Node 20+, Docker.

```bash
cp .env.example .env               # LLM_PROVIDER=mock works with no key
docker compose up -d db            # Postgres on localhost:5433
```

```bash
cd backend
python -m venv .venv && .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head
python seed.py                     # wipes and loads synthetic demo data
uvicorn app.main:app --reload      # http://localhost:8000/docs
```

```bash
cd frontend
npm install
npm run dev                        # http://localhost:3000
```

**Demo accounts** (password: `DEMO_PASSWORD` in [`backend/seed.py`](backend/seed.py)):
`trainee1@saathi.test` … `trainee10@saathi.test`, `supervisor1@saathi.test` (trainees 1–5),
`supervisor2@saathi.test` (trainees 6–10), `admin@saathi.test`.

To use a real LLM, set `LLM_PROVIDER=groq` and `GROQ_API_KEY` in `.env`
(free key: <https://console.groq.com/keys>).

### Tests and checks

```bash
cd backend && ruff check . && mypy app eval seed.py && pytest --cov
```

```bash
cd frontend && npm run lint && npm run typecheck && npm test
```

CI runs all of these on every push, plus Alembic migrations, `alembic check` and the seed
against a real Postgres service.

## Deploying

See [docs/deploy.md](docs/deploy.md) (Neon + Render + Vercel, all free tiers).

## Project layout

```
backend/
  app/
    routers/       HTTP layer (auth, courses, roleplay, supervisor, admin)
    services/      business logic (evaluator, roleplay, competency, usage, quiz…)
    repositories/  database queries
    llm/           LLMClient protocol, Groq/Gemini/Mock clients, prompts
    personas.py    the six synthetic client personas
  alembic/         migrations
  eval/            benchmark transcripts, metrics, runner, results
  tests/           pytest (API + services, MockLLMClient)
  seed.py, seed_content.py
frontend/
  app/             pages (learn, practice, progress, supervisor, admin)
  components/      shared UI (charts, feedback, transcript…)
  lib/             API client, auth, i18n, chart geometry (+ Vitest tests)
  messages/        en.json, hi.json
  public/sw.js     service worker
docs/              deployment guide, screenshots
```

## Known limitations

- Feedback text from the evaluator is English even when the UI is in Hindi.
- Only lessons a trainee has already opened are available offline.
- The JWT lives in `localStorage` (simple for a cross-origin demo, but XSS-sensitive); a
  production build would use an httpOnly cookie behind a same-origin proxy.
- The client model can occasionally drop a scripted cue later than instructed, or not at all.
  The evaluator then correctly reports the cue as "not surfaced" rather than "missed".
