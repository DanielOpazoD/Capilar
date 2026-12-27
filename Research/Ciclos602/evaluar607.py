"""Réplica sellada frente a 600 y 606. Los exámenes anteriores se conservan como retrospectivos."""

import csv

import numpy as np

from datos602 import WORK
from decision605 import cached, decide, rules
from decision607 import read607, score607
from evaluar606 import EXAMS, decisions, frontier, paired, stats, write
from red604 import rows

NEW = ("nueva", "otrasLuces", "copias", "swiftB")


def collect(key):
    pred, _ = decisions(key)
    a = cached(key)
    pr = np.load(WORK / (key + "_par.npy"))
    t, s, v = score607(*a, pr)
    any607 = {m: read607(*a, pr, m) for m in ["607", "607S"]}
    pred.update(any607)
    pred["corteSolo"] = decide(*a, {**rules()["general"], "cut": 0.58})
    pred["sinCorregir"] = np.where(np.isfinite(pred["607"]), a[0]["net"], np.nan)
    if key == "copias":
        for d in pred.values():
            np.testing.assert_allclose(d[::8], d[3::8], atol=0.0002, equal_nan=True)
    return rows(key), pred, t, np.where(v, s, -np.inf)


def summarize(key, meta, out, clock, score):
    result = {m: stats(meta, d, out["600"]) for m, d in out.items()}
    delta = {
        m: paired(meta, out["607"], out[m])
        for m in ["600", "606", "588B", "corteSolo"]
        if m in out
    }
    for m in ["600", "606", "606S", "607", "607S", "corteSolo", "588B"]:
        if m not in out:
            continue
        r = result[m]
        a = r["tramos"]["todas"]
        print(
            key,
            m,
            a["n"],
            a["cifras"],
            a["estricto"],
            a["flexible"],
            round(a["mae"] or 0, 3),
            r["fp"],
            r["anticipa"],
            r["bruto"],
            round(r["u2"], 2),
        )
    return {
        "modelos": result,
        "diferencias": delta,
        "orden": frontier(meta, score, clock, out["600"]),
        "independiente": key in NEW,
    }


def main():
    results = {}
    pool = []
    cols = [
        "600",
        "600estricto",
        "600R",
        "588B",
        "606",
        "606S",
        "607",
        "607S",
        "corteSolo",
        "sinCorregir",
    ]
    with (WORK / "Predicciones607.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["serie", "independiente607", "id", "grupo", "caso", "t90", "tardio", *cols]
        )
        for key in NEW + EXAMS:
            if (
                key in ("swiftB", "historico", "swift")
                and not (WORK / (key + "_par.npy")).exists()
            ):
                continue
            meta, out, clock, score = collect(key)
            assert len({r["id"] for r in meta}) == len(clock) == len(meta)
            results[key] = summarize(key, meta, out, clock, score)
            if key in NEW:
                pool.append((meta, out, clock, score))
            for i, r in enumerate(meta):
                w.writerow(
                    [
                        key,
                        int(key in NEW),
                        r["id"],
                        r["grupo"],
                        r["caso"],
                        r["verdad"],
                        r.get("tardio"),
                        *[
                            out[k][i] if k in out and np.isfinite(out[k][i]) else None
                            for k in cols
                        ],
                    ]
                )
    if len(pool) == len(NEW):
        shared = [k for k in cols if all(k in x[1] for x in pool)]
        meta = [r for piece in pool for r in piece[0]]
        assert len({r["grupo"] for r in meta}) == 3072
        out = {k: np.concatenate([x[1][k] for x in pool]) for k in shared}
        results["total"] = summarize(
            "total",
            meta,
            out,
            np.concatenate([x[2] for x in pool]),
            np.concatenate([x[3] for x in pool]),
        )
        results["total"].update(independiente=True, agregado=True)
    write(results, "607")


if __name__ == "__main__":
    main()
