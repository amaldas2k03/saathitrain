import json
from pathlib import Path

import pytest

from app.models import Criterion
from app.personas import PERSONAS
from eval.metrics import agreement, precision_recall, quadratic_kappa

TRANSCRIPTS = Path(__file__).parents[1] / "eval" / "transcripts.json"


def test_agreement() -> None:
    a = agreement([1, 3, 5, 2], [1, 4, 3, 2])
    assert a == {"exact": 0.5, "within1": 0.75, "mae": 0.75}


def test_quadratic_kappa() -> None:
    assert quadratic_kappa([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1.0
    assert quadratic_kappa([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == pytest.approx(-1.0)
    assert 0 < quadratic_kappa([1, 2, 3, 4, 5], [1, 3, 3, 4, 4]) < 1
    assert quadratic_kappa([3, 3], [3, 3]) == 1.0  # no variance -> defined as perfect


def test_precision_recall() -> None:
    assert precision_recall({1, 2}, {2, 3}) == (0.5, 0.5)
    assert precision_recall(set(), set()) == (1.0, 1.0)


def test_benchmark_dataset_is_well_formed() -> None:
    cases = json.loads(TRANSCRIPTS.read_text(encoding="utf-8"))
    personas = {p["slug"]: p for p in PERSONAS}
    assert len(cases) == 20
    assert len({c["id"] for c in cases}) == 20
    for c in cases:
        cue_ids = {cue["id"] for cue in personas[c["persona"]]["risk_cues"]}
        assert set(c["expected"]) == set(Criterion)
        assert all(1 <= s <= 5 for s in c["expected"].values())
        assert set(c["expected_missed"]) <= cue_ids
        assert c["turns"][0][0] == "C" and {r for r, _ in c["turns"]} == {"C", "T"}
