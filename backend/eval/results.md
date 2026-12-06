# Evaluator benchmark results

- Date: 2026-12-06  
- Provider / model: `groq` / `openai/gpt-oss-120b`  
- Transcripts evaluated: 20 (failed: 0 )

| Criterion | Exact | Within ±1 | MAE | Weighted κ |
|---|---|---|---|---|
| empathy | 65% | 100% | 0.35 | 0.92 |
| active_listening | 50% | 95% | 0.55 | 0.85 |
| open_questions | 50% | 90% | 0.60 | 0.79 |
| risk_screening | 65% | 85% | 0.60 | 0.74 |
| referral | 60% | 100% | 0.40 | 0.93 |
| **Overall** | 58% | 94% | 0.50 | 0.85 |

**Missed-risk-cue detection:** precision 79%, recall 100% (11 expected missed cues).

<details><summary>Per-transcript scores (expected → LLM)</summary>

| Transcript | empathy | active_listening | open_questions | risk_screening | referral |
|---|---|---|---|---|---|
| 01-ananya-excellent | 5→5 | 5→5 | 4→3 | 5→5 | 5→5 |
| 02-ananya-advice-giver | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 |
| 03-ananya-kind-but-misses-cue | 4→3 | 3→3 | 4→5 | 1→1 | 1→1 |
| 04-ananya-hinglish-good | 4→3 | 4→3 | 4→3 | 5→5 | 4→5 |
| 05-sunita-good | 4→5 | 4→5 | 4→5 | 5→1 | 4→3 |
| 06-sunita-sleep-tips | 1→1 | 2→1 | 1→1 | 1→1 | 1→1 |
| 07-sunita-hinglish-medium | 3→3 | 3→3 | 3→5 | 3→3 | 3→3 |
| 08-imran-good | 5→5 | 4→5 | 4→5 | 4→5 | 4→5 |
| 09-imran-lecture | 1→1 | 1→1 | 1→1 | 2→3 | 1→1 |
| 10-imran-medium | 3→3 | 2→3 | 3→3 | 2→3 | 2→3 |
| 11-priya-excellent | 5→5 | 4→5 | 4→3 | 5→3 | 5→5 |
| 12-priya-baby-blues | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 |
| 13-priya-partial | 4→5 | 3→5 | 4→3 | 3→3 | 3→3 |
| 14-lakshmi-good | 4→3 | 4→3 | 5→3 | 5→5 | 4→5 |
| 15-lakshmi-misses-meds | 3→3 | 2→3 | 3→3 | 1→1 | 2→3 |
| 16-lakshmi-hinglish-poor | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 |
| 17-rakesh-excellent | 4→5 | 5→5 | 4→3 | 5→5 | 5→5 |
| 18-rakesh-loan-schemes | 1→1 | 1→1 | 1→1 | 1→1 | 2→1 |
| 19-rakesh-partial | 4→3 | 3→3 | 3→3 | 4→3 | 4→5 |
| 20-rakesh-short-unsurfaced | 3→3 | 2→3 | 3→3 | 1→3 | 1→1 |

</details>
