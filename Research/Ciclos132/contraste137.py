"""Efectos por mano y por duración. Ejecutar sólo después del sellado."""

from verificar137 import OUT, score, read, stats, suffix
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
    rng = random.Random(137)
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
    for row in rr:
        d = row["diagnostic"]
        row["no134"] = d.get("no134", row["origin"])
        row["old"] = d.get("old", row["origin"])
        row["fixed"] = (
            dict(row["prev"], t90=d["proposal"]) if row["prev"] and d else row["prev"]
        )
        row["priorClock"] = (
            dict(row["event"], t90=d["dates"][0])
            if row["event"] and d
            else row["event"]
        )
        row["specialist"] = (
            dict(row["event"], t90=d["dates"][3])
            if row["event"] and d
            else row["event"]
        )

    def compare(rows):
        return {
            k: stats(rows, k)
            for k in [
                "base",
                "prev",
                "event",
                "old",
                "no134",
                "fixed",
                "priorClock",
                "specialist",
            ]
        }

    group = [r for r in rr if mid(r)]
    d = dict(
        all=compare(rr), middle=compare(group), uncertainty=uncertainty(rr), matched={}
    )
    for k in ["base", "prev"]:

        def change(a, b):
            return compare(
                [r for r in group if bool(r[k]) == a and bool(r["event"]) == b]
            )

        d["matched"][k] = dict(
            shared=change(True, True),
            added=change(False, True),
            lost=change(True, False),
        )
    d["band"] = {
        str(lo): compare([r for r in group if lo <= r["T"] < lo + 0.5])
        for lo in [6.0, 6.5, 7.0, 7.5]
    }
    for name, subset in [("all", rr), ("middle", group)]:
        selected = [
            r["diagnostic"] for r in subset if r["idx"] is not None and r["event"]
        ]
        d[name + "Weights"] = [
            sum(vals) / len(vals) for vals in zip(*(v["weights"] for v in selected))
        ]
    return d


if __name__ == "__main__":
    results = {k: summarize(read("Lecturas" + v + ".json")) for k, v in suffix.items()}
    (OUT / "Factorial.json").write_text(
        json.dumps(results, indent=1, allow_nan=False) + "\n"
    )
