"""Análisis secundario por mano. No interviene en el lector ni en su selección."""

import json
from statistics import median
from verificar173 import OUT, read, score, stats


def robustness(rows, k):
    # Cuatro cambios de captura, misma anatomía y misma curva de referencia.
    by_hand = {}
    for r in rows:
        slot = r["slot"]
        group = by_hand.setdefault(r["seed"], {})
        assert slot not in group and (r["T"] is None) == (slot % 2 == 1)
        group[slot] = r
    assert len(by_hand) == 96
    counts = {z: [0] * 5 for z in ["valid", "hit", "fp"]}
    spans = []
    for group in by_hand.values():
        assert sorted(group) == list(range(8))
        assert len({r["T"] for r in group.values()}) == 2
        tested = [(r, score(r, r[k])) for r in group.values()]
        for name in counts:
            counts[name][sum(bool(s[name]) for r, s in tested)] += 1
        values = [r[k]["t90"] for r, s in tested if s["valid"]]
        if len(values) > 1:
            spans.append(max(values) - min(values))
    for name, bins in counts.items():
        assert sum(bins) == 96
        assert sum(i * n for i, n in enumerate(bins)) == stats(rows, k)[name]
    return dict(
        handsByNumberOfConditions=counts,
        handsWithMultipleEstimates=len(spans),
        medianRange=median(spans) if spans else None,
        maxRange=max(spans, default=None),
        rangeAtLeastHalf=sum(v >= 0.5 for v in spans),
        conditions={
            label: stats([r for r in rows if r["slot"] // 2 == i], k)
            for i, label in enumerate(["reference", "light", "motion", "both"])
        },
    )


if __name__ == "__main__":
    rows = read("LecturasEstres.json")
    result = {k: robustness(rows, k) for k in ("base", "prior154", "prior166", "event")}
    (OUT / "Estabilidad.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )
    for k in ("prior166", "event"):
        print(k, result[k]["handsByNumberOfConditions"])
