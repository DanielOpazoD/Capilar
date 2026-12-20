"""Efectos por mano y por duración. Ejecutar sólo después del sellado."""

from verificar131 import OUT, score, read, stats, suffix
from medir import quantile
import random, json


def mid(r):
    return 6 <= (r["T"] or 0) < 8


def uncertainty(rows):
    # Un sorteo incluye todas las variantes y todos los videos de cada mano.
    hands = sorted({r["seed"] for r in rows if mid(r)})

    def cell(hand):
        rr = [r for r in rows if r["seed"] == hand and mid(r)]
        v = [len(rr)]
        for k in ("base", "event"):
            s = stats(rr, k)
            v.extend([s["valid"], s["hit"], s["valid"] * (s["mae"] or 0)])
        return v

    sample = [cell(h) for h in hands]
    rng = random.Random(131)
    out = {k: [] for k in ["coverage", "yield", "precision", "mae"]}
    if sample:
        for _ in range(10000):
            n, a, b, c, x, y, z = [
                sum(col) for col in zip(*rng.choices(sample, k=len(sample)))
            ]
            out["coverage"].append((x - a) / n)
            out["yield"].append((y - b) / n)
            if a * x:
                out["precision"].append(y / x - b / a)
                out["mae"].append(z / x - c / a)

    def interval(v):
        v.sort()
        return dict(draws=len(v), low=quantile(v, 0.025), high=quantile(v, 0.975))

    return dict(
        hands=len(hands), draws=10000, delta={k: interval(v) for k, v in out.items()}
    )


def summarize(rr):
    keys = ["prev", "oldNew", "newOld", "event", "noVotes", "no128", "base", "origin"]
    for row in rr:
        for k in ("oldNew", "newOld", "noVotes", "no128"):
            row[k] = row["secondary"][k] if row["secondary"] else row["origin"]
        for k, v in [("prev", "oldNew"), ("event", "newOld")]:
            assert bool(row[k]) == bool(row[v])

    def compare(rows):
        return {k: stats(rows, k) for k in keys}

    subset = [r for r in rr if mid(r)]
    summary = dict(all=compare(rr), middle=compare(subset), uncertainty=uncertainty(rr))
    summary["bands"] = {
        str(lo): compare([r for r in subset if lo <= r["T"] < lo + 0.5])
        for lo in [6, 6.5, 7, 7.5]
    }
    summary["matched"] = {}
    for j in ["base", "prev"]:
        a = [r for r in subset if score(r, r[j])["valid"]]
        b = [r for r in subset if score(r, r["event"])["valid"]]
        summary["matched"][j] = dict(
            shared=compare([r for r in a if r in b]),
            gained=compare([r for r in b if r not in a]),
            lost=compare([r for r in a if r not in b]),
        )
        for k in ["origin", "base", "prev"]:
            summary["all"][k]["newAgainst"] = sorted(
                set(summary["all"]["event"]["fpKeys"])
                - set(summary["all"][k]["fpKeys"])
            )
    summary["margin"] = {}
    for lo, hi in [(0, 6), (6, 7.7), (7.7, 8), (8, 10)]:
        valid = [
            r for r in rr if r["secondary"] and lo <= r["secondary"]["potential"] < hi
        ]
        summary["margin"][str(lo)] = {
            k: stats([r for r in valid if a <= r["diagnostic"]["margin"] < b], "event")
            for k, a, b in [("small", 0, 0.5), ("large", 0.5, 1e9)]
        }
    return summary


if __name__ == "__main__":
    results = {k: summarize(read("Lecturas" + v + ".json")) for k, v in suffix.items()}
    (OUT / "Factorial.json").write_text(
        json.dumps(results, indent=1, allow_nan=False) + "\n"
    )
