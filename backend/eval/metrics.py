"""Agreement metrics for 1-5 rubric scores (no numpy/sklearn needed at this size)."""


def agreement(expected: list[int], predicted: list[int]) -> dict[str, float]:
    n = len(expected)
    diffs = [abs(e - p) for e, p in zip(expected, predicted, strict=True)]
    return {
        "exact": sum(d == 0 for d in diffs) / n,
        "within1": sum(d <= 1 for d in diffs) / n,
        "mae": sum(diffs) / n,
    }


def quadratic_kappa(a: list[int], b: list[int], k: int = 5) -> float:
    """Quadratic-weighted Cohen's kappa for ratings in 1..k."""
    n = len(a)
    observed = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b, strict=True):
        observed[x - 1][y - 1] += 1
    hist_a = [sum(row) for row in observed]
    hist_b = [sum(observed[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num += w * observed[i][j]
            den += w * hist_a[i] * hist_b[j] / n
    return 1.0 if den == 0 else 1 - num / den


def precision_recall(expected: set, predicted: set) -> tuple[float, float]:
    tp = len(expected & predicted)
    precision = tp / len(predicted) if predicted else 1.0
    recall = tp / len(expected) if expected else 1.0
    return precision, recall
