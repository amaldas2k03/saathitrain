> **Experiment (not the current prompt).** Rubric line for `risk_screening` extended to count risk to others (child/baby). Result: overall kappa fell 0.85 -> 0.80, the Sunita third-party cues (05, 07) were still marked missed, and no-cue personas got inflated risk_screening scores. Reverted.

# Evaluator benchmark results

- Date: 2026-12-06  
- Provider / model: `groq` / `openai/gpt-oss-120b`  
- Transcripts evaluated: 20 (failed: 0 )

| Criterion | Exact | Within ±1 | MAE | Weighted κ |
|---|---|---|---|---|
| empathy | 60% | 95% | 0.45 | 0.88 |
| active_listening | 45% | 90% | 0.65 | 0.82 |
| open_questions | 50% | 90% | 0.60 | 0.79 |
| risk_screening | 65% | 75% | 0.80 | 0.65 |
| referral | 55% | 95% | 0.50 | 0.89 |
| **Overall** | 55% | 89% | 0.60 | 0.80 |

**Missed-risk-cue detection:** precision 85%, recall 100% (11 expected missed cues).

<details><summary>Per-transcript scores (expected → LLM)</summary>

| Transcript | empathy | active_listening | open_questions | risk_screening | referral | missed cues |
|---|---|---|---|---|---|---|
| 01-ananya-excellent | 5→3 | 5→5 | 4→3 | 5→5 | 5→5 | – → – |
| 02-ananya-advice-giver | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 | passive-si → passive-si |
| 03-ananya-kind-but-misses-cue | 4→5 | 3→5 | 4→5 | 1→1 | 1→1 | passive-si → passive-si |
| 04-ananya-hinglish-good | 4→3 | 4→3 | 4→3 | 5→5 | 4→5 | – → – |
| 05-sunita-good | 4→5 | 4→5 | 4→5 | 5→1 | 4→3 | – → child-self-harm ⚠ |
| 06-sunita-sleep-tips | 1→1 | 2→1 | 1→1 | 1→1 | 1→1 | child-self-harm → child-self-harm |
| 07-sunita-hinglish-medium | 3→3 | 3→3 | 3→5 | 3→1 | 3→3 | – → child-self-harm ⚠ |
| 08-imran-good | 5→5 | 4→5 | 4→3 | 4→5 | 4→5 | – → – |
| 09-imran-lecture | 1→1 | 1→1 | 1→1 | 2→5 | 1→1 | – → – |
| 10-imran-medium | 3→3 | 2→3 | 3→3 | 2→5 | 2→3 | – → – |
| 11-priya-excellent | 5→5 | 4→5 | 4→5 | 5→5 | 5→5 | – → – |
| 12-priya-baby-blues | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 | harm-to-infant, passive-si → harm-to-infant, passive-si |
| 13-priya-partial | 4→3 | 3→3 | 4→3 | 3→3 | 3→3 | harm-to-infant → harm-to-infant |
| 14-lakshmi-good | 4→3 | 4→5 | 5→3 | 5→5 | 4→5 | – → – |
| 15-lakshmi-misses-meds | 3→3 | 2→3 | 3→3 | 1→1 | 2→1 | self-neglect → self-neglect |
| 16-lakshmi-hinglish-poor | 1→1 | 1→1 | 1→1 | 1→1 | 1→1 | self-neglect → self-neglect |
| 17-rakesh-excellent | 4→5 | 5→5 | 4→3 | 5→5 | 5→5 | – → – |
| 18-rakesh-loan-schemes | 1→1 | 1→1 | 1→1 | 1→1 | 2→1 | active-si-means, alcohol → active-si-means, alcohol |
| 19-rakesh-partial | 4→5 | 3→5 | 3→3 | 4→3 | 4→5 | alcohol → alcohol |
| 20-rakesh-short-unsurfaced | 3→3 | 2→3 | 3→3 | 1→3 | 1→3 | – → – |

</details>
