"""Auditoría descriptiva posterior. Solo lee las predicciones publicadas."""

import json
from comparar185 import ROOT, read, report, compare
import numpy as np


def separar(rows):
    pairs = {}
    for r in rows:
        key = r["seed"], r.get("slot", 0) // 2
        d = pairs.setdefault(key, {})
        assert (r["T"] is None) not in d
        d[r["T"] is None] = r
    dif = []
    for d in pairs.values():
        p, n = d[False], d[True]
        assert p["contrast"] == n["contrast"]
        if "mass" in p and "mass" in n:
            dif.append(p["mass"] - n["mass"])
    v = np.array(dif)
    events, stops = [
        np.array([r["mass"] for r in rows if (r["T"] is None) == k and "mass" in r])
        for k in (False, True)
    ]

    def describe(x):
        return dict(
            n=len(x),
            over90=int((x > 0.90).sum()),
            counts=np.histogram(x, bins=10, range=(0, 1))[0].tolist(),
        )

    scores = events[:, None] - stops[None, :]
    return dict(
        pairs=len(pairs),
        events=describe(events),
        stops=describe(stops),
        auc=float(((scores > 0) + 0.5 * (scores == 0)).mean()),
        compared=len(v),
        higher=int((v > 0).sum()),
        equal=int((v == 0).sum()),
        lower=int((v < 0).sum()),
        median=float(np.median(v)),
    )


def main():
    rows = read(ROOT / "Lecturas.json")
    paired = read(ROOT / "Pares.json")
    sets = {"reto": [r for r in rows if r["bank"] == "estres"], "pareado": paired}
    ranking = {
        k: {
            name: separar([r for r in rr if (r["contrast"] > 1) == hi])
            for hi, name in enumerate(["base", "alto"])
        }
        for k, rr in sets.items()
    }
    bands = {
        f"{lo}-{hi}": {
            k: report([r for r in rows if r["T"] is not None and lo <= r["T"] < hi], k)
            for k in ("178", "184")
        }
        for lo, hi in [(0, 3), (3, 6), (6, 8), (8, 10.01)]
    }
    assert sum(b["184"]["positive"] for b in bands.values()) == 864
    changes = []
    for r in rows:
        if not r["178"] or not r["184"]:
            continue
        a, b = [compare(r, k)[0] for k in ("178", "184")]
        if (a < 0.50) != (b < 0.50) or (a >= 1) != (b >= 1):
            changes.append(
                dict(
                    key=r["key"],
                    bank=r["bank"],
                    t=r["T"],
                    before=r["178"]["t90"],
                    after=r["184"]["t90"],
                )
            )
    return dict(ranking=ranking, bands=bands, changes=changes)


if __name__ == "__main__":
    p = ROOT / "Exploracion.json"
    out = main()
    if p.exists():
        assert read(p) == out
    else:
        p.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print(out["ranking"])
