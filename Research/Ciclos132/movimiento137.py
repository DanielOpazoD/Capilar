"""Exploración posterior. Comparación pareada entre las cuatro versiones de cada mano."""

import json, random
from statistics import mean
from verificar137 import OUT, read, score
from medir import quantile


def compare(arms, key, ref):
    def pair(r):
        if key == "proposal":
            return r["secondary"]["potential"]
        return score(r, r[key])["t"]

    values = []
    for h in arms:
        a, b = h[0], h[ref]
        assert a["T"] == b["T"]
        left, right = pair(a), pair(b)
        if left is None or right is None:
            continue
        values.append(
            (right - left, abs(right - b["T"]) - abs(left - a["T"]), abs(right - left))
        )
    if not values:
        return dict(n=0)
    randomizer = random.Random(136)
    diffs = sorted(
        mean(randomizer.choices([v[0] for v in values], k=len(values)))
        for _ in range(5000)
    )
    return dict(
        n=len(values),
        meanShift=mean(v[0] for v in values),
        interval95=[quantile(diffs, p) for p in [0.025, 0.975]],
        meanAbsoluteShift=mean(v[2] for v in values),
        changeMAE=mean(v[1] for v in values),
    )


def run():
    rr = read("LecturasEstres.json")
    hands = {}
    for r in rr:
        if r["T"] is not None:
            hands.setdefault(r["seed"], {})[r["slot"]] = r
    assert len(hands) == 96 and all(set(h) == {0, 2, 4, 6} for h in hands.values())
    res = {
        mode: {
            k: compare(hands.values(), k, j)
            for k in ("proposal", "base", "prev", "event")
        }
        for mode, j in zip(["light", "motion", "both"], [2, 4, 6])
    }
    (OUT / "Movimiento.json").write_text(
        json.dumps(res, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
