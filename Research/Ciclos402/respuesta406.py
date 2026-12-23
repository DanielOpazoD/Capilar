"""Cuánto se desplazan los relojes al alargar el T90 en la misma escena."""

import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent


def response(rows, details):
    assert len(details) == len(rows)
    other = {(d["key"], d["T"]): d for d in details}
    assert len(other) == len(rows)
    rows = [r.copy() for r in rows]
    for r in rows:
        d = other[r["key"], r["T"]]
        assert r["sha"] == d["sha"] and abs(d["Plong"] - r["plong"]) < 1e-5
        r.update(d)
    groups = defaultdict(list)
    assert len(rows) == 144
    for r in rows:
        groups[r["key"]].append(r)
    assert len(groups) == 48
    for g in groups.values():
        g.sort(key=lambda r: r["T"])
        assert [r["T"] for r in g] == [6.5, 7.5, 8.5]
        for key in ("seed", "light", "motion", "crf", "family", "start"):
            assert len({r[key] for r in g}) == 1
    by_hand = defaultdict(list)
    for a, b, c in groups.values():
        by_hand[a["seed"]].append((a, b, c))
    assert len(by_hand) == 6 and all(len(z) == 8 for z in by_hand.values())

    def summary(z):
        full = [c["median"] - a["median"] for a, b, c in z]
        dt = [c["clock"] - a["clock"] for a, b, c in z]
        return {
            "n": len(z),
            "change": mean(dt),
            "continuousMeanChange": mean(full),
            "continuousMedianChange": median(full),
            "continuousPositive": sum(x > 0 for x in full),
            "continuousOrdered": sum(
                a["median"] < b["median"] < c["median"] for a, b, c in z
            ),
            "probabilityOrdered": sum(a["p8"] < b["p8"] < c["p8"] for a, b, c in z),
            "lateExpertOrdered": sum(
                a["nearLate"] < b["nearLate"] < c["nearLate"] for a, b, c in z
            ),
            "median": median(dt),
            "positive": sum(x > 0 for x in dt),
            "ordered": sum(a["clock"] < b["clock"] < c["clock"] for a, b, c in z),
            "pLongChange": mean(c["plong"] - a["plong"] for a, b, c in z),
        }

    result = {
        "total": summary(groups.values()),
        "hands": {s: summary(g) for s, g in by_hand.items()},
    }
    result["times"] = {}
    for t in (6.5, 7.5, 8.5):
        z = [r for r in rows if r["T"] == t]
        data = {
            "meanMedian": mean(r["median"] for r in z),
            "meanP8": mean(r["p8"] for r in z),
            "meanExpertLate": mean(r["nearLate"] for r in z),
            "meanClock": mean(r["clock"] for r in z),
            "meanLong": mean(r["plong"] for r in z),
        }
        for k in ("anterior", "referencia", "final"):
            emitted = [r for r in z if r[k]]
            early = [r for r in emitted if r[k]["at"] + 1e-7 < r["start"] + t]
            ok = [r[k] for r in emitted if r not in early]
            useful = sum(
                v["side"] == 1 if t >= 8 else v["side"] == -1 and abs(v["t"] - t) < 0.5
                for v in ok
            )
            data[k] = {
                "answer": len(emitted),
                "early": len(early),
                "useful": useful,
                "under": sum(v["side"] == -1 and t >= 8 for v in ok),
            }
        result["times"][str(t)] = data
    return result


if __name__ == "__main__":
    out = response(
        *(
            json.loads((HERE / filename).read_text())
            for filename in ["Desafio406.json", "Continuo406.json"]
        )
    )
    (HERE / "Respuesta406.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )
