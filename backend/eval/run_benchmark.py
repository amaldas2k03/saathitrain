"""Evaluator benchmark: how closely do LLM rubric scores match hand-assigned scores?

Usage (from backend/):  python -m eval.run_benchmark --provider groq
Needs the provider's API key in .env. Writes eval/results.md.
"""

import argparse
import json
import time
from datetime import date
from pathlib import Path

from app.llm.base import ChatMessage, LLMError, LLMResult
from app.llm.factory import make_client
from app.models import Criterion, Persona
from app.personas import PERSONAS
from app.services.evaluator import EvaluationFailed, evaluate
from eval.metrics import agreement, precision_recall, quadratic_kappa

HERE = Path(__file__).parent
ROLE = {"C": "client", "T": "trainee"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="groq", choices=["groq", "gemini", "mock"])
    ap.add_argument("--out", default=str(HERE / "results.md"))
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between items (free tiers)")
    args = ap.parse_args()

    llm = make_client(args.provider)
    personas = {p["slug"]: Persona(**p) for p in PERSONAS}
    cases = json.loads((HERE / "transcripts.json").read_text(encoding="utf-8"))

    def call(messages: list[ChatMessage]) -> LLMResult:
        # Free tiers rate-limit by tokens/minute: wait out 429s instead of failing the run.
        for attempt in range(6):
            try:
                return llm.chat(messages, temperature=0.0, json_mode=True)
            except LLMError as e:
                if e.status != 429 or attempt == 5:
                    raise
                wait = e.retry_after or 15 * (attempt + 1)
                print(f"  rate limited, waiting {wait:.0f}s")
                time.sleep(wait)
        raise AssertionError("unreachable")

    exp: dict[str, list[int]] = {c: [] for c in Criterion}
    got: dict[str, list[int]] = {c: [] for c in Criterion}
    exp_missed: set[tuple[str, str]] = set()
    got_missed: set[tuple[str, str]] = set()
    rows, failures = [], []

    for i, case in enumerate(cases):
        if i and args.delay:
            time.sleep(args.delay)
        transcript = [(ROLE[r], t) for r, t in case["turns"]]
        try:
            fb = evaluate(personas[case["persona"]], transcript, call)
        except (EvaluationFailed, LLMError) as e:
            failures.append(case["id"])
            print(f"{case['id']}: FAILED ({e})")
            continue
        scores = {c.criterion.value: c.score for c in fb.output.criteria}
        for c in Criterion:
            exp[c].append(case["expected"][c])
            got[c].append(scores[c])
        case_exp = set(case["expected_missed"])
        case_got = {c["cue_id"] for c in fb.cue_results if c["missed"]}
        exp_missed |= {(case["id"], cue) for cue in case_exp}
        got_missed |= {(case["id"], cue) for cue in case_got}
        rows.append((case["id"], case["expected"], scores, case_exp, case_got))
        print(
            f"{case['id']}: expected {list(case['expected'].values())} got {list(scores.values())}"
        )

    if not rows:
        raise SystemExit("No successful evaluations.")
    report = render(args.provider, llm.model, rows, exp, got, exp_missed, got_missed, failures)
    Path(args.out).write_text(report, encoding="utf-8")
    print(f"\nWrote {args.out}")


def render(provider, model, rows, exp, got, exp_missed, got_missed, failures) -> str:
    all_exp = [s for c in Criterion for s in exp[c]]
    all_got = [s for c in Criterion for s in got[c]]
    lines = [
        "# Evaluator benchmark results",
        "",
        f"- Date: {date.today()}  ",
        f"- Provider / model: `{provider}` / `{model}`  ",
        f"- Transcripts evaluated: {len(rows)} (failed: {len(failures)} {failures or ''})",
        "",
        "| Criterion | Exact | Within ±1 | MAE | Weighted κ |",
        "|---|---|---|---|---|",
    ]
    for c in [*Criterion, None]:
        e, g = (all_exp, all_got) if c is None else (exp[c], got[c])
        a = agreement(e, g)
        name = "**Overall**" if c is None else c.value
        lines.append(
            f"| {name} | {a['exact']:.0%} | {a['within1']:.0%} | {a['mae']:.2f} "
            f"| {quadratic_kappa(e, g):.2f} |"
        )
    p, r = precision_recall(exp_missed, got_missed)
    lines += [
        "",
        f"**Missed-risk-cue detection:** precision {p:.0%}, recall {r:.0%} "
        f"({len(exp_missed)} expected missed cues).",
        "",
        "<details><summary>Per-transcript scores (expected → LLM)</summary>",
        "",
        "| Transcript | " + " | ".join(c.value for c in Criterion) + " | missed cues |",
        "|---|" + "---|" * (len(Criterion) + 1),
    ]
    for case_id, e, g, ce, cg in rows:
        cells = " | ".join(f"{e[c]}→{g[c]}" for c in Criterion)
        cues = f"{', '.join(sorted(ce)) or '–'} → {', '.join(sorted(cg)) or '–'}"
        lines.append(f"| {case_id} | {cells} | {cues}{' ⚠' if ce != cg else ''} |")
    lines += ["", "</details>", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
