"""Comparación emparejada. Se conservan los controles imposibles y las pérdidas técnicas."""

import csv
import json
import sys
from collections import Counter

import numpy as np

from decision593 import HERE, WORK, rows

EXAMS = ("nuevo", "adverso", "cuadros", "externo")
EXTRA = ("parcial", "menos1", "menos3")
METHODS = (
    "base",
    "revision",
    "expansion",
    "union",
    "centro",
    "espectro",
    "geometria",
    "virtual",
)


def summary(records, d, b):
    true = np.array([r["verdad"] or 0 for r in records])
    k = np.array([r["caso"] for r in records])
    _, g = np.unique([r["grupo"] for r in records], return_inverse=True)
    reach = true > 0
    late = k == "pendiente"
    neg = ~reach & ~late
    finite = np.isfinite(d)
    prior = np.isfinite(b)
    hit = reach & finite & (abs(d - true) < 0.5)
    old = reach & prior & (abs(b - true) < 0.5)
    both = reach & finite & prior
    assert np.all((d[finite] > 0) & (d[finite] <= 8))

    def count(m):
        return int(np.sum(m))

    def mae(a, m):
        return float(abs(a[m] - true[m]).mean()) if m.any() else None

    def report(m):
        return {
            "n": count(m),
            "cifras": count(m & finite),
            "aciertos": count(m & hit),
            "mae": mae(d, m & finite),
        }

    delta = np.bincount(g, weights=hit.astype(int) - old)
    n = np.bincount(g, weights=reach.astype(int))
    rng = np.random.default_rng(594)
    sample = rng.integers(0, len(delta), (3000, len(delta)))
    draws = 100 * delta[sample].sum(1) / n[sample].sum(1)
    return {
        "llegadas": report(reach),
        "lentas": report(true >= 6),
        "limite": report(true >= 7.5),
        "controles": count(neg),
        "fp": count(neg & finite),
        "nuevos": count(neg & finite & ~prior),
        "clases": dict(Counter(k[neg & finite].tolist())),
        "nuevas": dict(Counter(k[neg & finite & ~prior].tolist())),
        "copias": count(k == "copia"),
        "pendientes": count(late),
        "anticipa": count(late & finite),
        "anticipaNueva": count(late & finite & ~prior),
        "gana": count(hit & ~old),
        "pierde": count(old & ~hit),
        "comun": count(both),
        "maeBaseComun": mae(b, both),
        "maeComun": mae(d, both),
        "cambioPP": 100 * (count(hit) - count(old)) / count(reach),
        "intervaloPP": np.percentile(draws, [2.5, 97.5]).tolist(),
    }


def evaluate(groups, path=None):
    results = {}
    table = []

    def value(a):
        return round(float(a), 7) if np.isfinite(a) else ""

    for name in groups:
        records = rows(name)
        with np.load(WORK / f"{name}_decision.npz") as f:
            d = dict(f)
        with np.load(WORK / f"{name}_detalle.npz") as f:
            c = dict(f)
        assert len({r["id"] for r in records}) == len(records) == len(d["base"])
        stats = results[name] = {}
        for key in METHODS:
            if key not in d:
                continue
            stats[key] = s = summary(records, d[key], d["base"])
            r = s["llegadas"]
            print(
                name,
                key,
                r["aciertos"],
                r["cifras"],
                round(r["mae"] or 0, 3),
                s["fp"],
                s["nuevos"],
                s["anticipa"],
                s["anticipaNueva"],
                s["clases"],
                flush=True,
            )
        for i, row in enumerate(records):
            table.append(
                [name, row["id"], row["grupo"], row["caso"], row["verdad"]]
                + [value(d[key][i]) if key in d else "" for key in METHODS]
                + [value(c[key][i]) for key in ("score", "drift", "spread")]
            )
    if path:
        (HERE / f"{path}.json").write_text(
            json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
        with (HERE / f"{path}.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                [
                    "banco",
                    "id",
                    "familia",
                    "caso",
                    "T90",
                    *METHODS,
                    "puntaje",
                    "deriva",
                    "dispersion_s",
                ]
            )
            writer.writerows(table)
    return results


if __name__ == "__main__":
    if len(sys.argv) > 1:
        evaluate(sys.argv[1:])
    else:
        evaluate([*EXAMS, *EXTRA], "Resultados594")
