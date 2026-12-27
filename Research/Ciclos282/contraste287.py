"""Diagnóstico de las parejas sin cambiar las decisiones. No se entrena con ellas."""

from metricas287 import ROOT, compare, report
from comparar287 import groups
from examen287 import store
import numpy as np
import csv


def matched(rows, file):
    lookup = {(r["bank"], r["seed"], r["slot"]): r for r in rows}
    pool = []
    with (ROOT / "banco" / file).open() as f:
        for v in csv.DictReader(f):
            a, b = (
                lookup[(v["group"], int(v["seed"]), int(v[k]))]
                for k in ["slot", "control"]
            )
            if 6 <= a["T"] < 8:
                assert b["T"] is None
                pool.append((a, b, v))
    return pool


def block(pool):
    assert pool
    data = {}
    for key in ("244", "256", "280", "286"):
        data[key] = dict(
            recovery=report([a for a, b, _ in pool], key),
            control=report([b for a, b, _ in pool], key),
            solved=sum(
                int(compare(a, key)[0] < 0.5 and not b[key]) for a, b, _ in pool
            ),
        )
    # Cada par compara dos predicciones individuales. El orden no establece por sí solo la admisión.
    both = [(a, b) for a, b, _ in pool if "retro" in a and "retro" in b]

    def channels(index):
        x = np.array([[r["retro"][index] for r in pair] for pair in both])
        return dict(
            rank=float(np.mean((x[:, 0] > x[:, 1]) + 0.5 * (x[:, 0] == x[:, 1]))),
            high=int((x[:, 0] > 0.90).sum()),
            falseHigh=int((x[:, 1] > 0.90).sum()),
        )

    return dict(
        pairs=len(pool),
        hands=len({a["seed"] for a, _, _ in pool}),
        models=data,
        scored=len(both),
        minNet=channels(6),
        cross=channels(3),
        hold=channels(7),
    )


def strata(rows, file):
    pool = matched(rows, file)

    def part(fn):
        return block([p for p in pool if fn(p[-1])])

    return dict(
        all=block(pool),
        glove=part(lambda r: r["gloved"] == "True"),
        bare=part(lambda r: r["gloved"] == "False"),
        near=part(lambda r: float(r["maxOnGrid"]) >= 0.89),
        motion=part(lambda r: r["intervention"] in ["movimiento", "ambos"]),
    )


def change(rows):
    ix = [a for a in rows if a["286"] and a["244"] is None]
    results = {}
    for k in ["base", "isotonic", "corrected", "network", "286"]:
        events = []
        for r in ix:
            if r["T"] is None:
                continue
            s = r["retro"]
            t = {
                "base": s[0],
                "isotonic": s[26],
                "corrected": s[22],
                "network": s[18],
                "286": r["286"]["t90"],
            }[k]
            if t < 10:
                events.append(t - r["T"])
        results[k] = dict(
            n=len(events),
            hit=sum(abs(t) < 0.5 for t in events),
            mae=float(np.mean(np.abs(events))) if events else None,
        )
    return results


if __name__ == "__main__":
    main, confirm, archive, _ = groups()
    doc = dict(
        main=strata(main, "Gemelos287.csv"),
        confirm=strata(confirm, "GemelosConfirmacion.csv"),
        added=dict(exam=change(main), confirm=change(confirm), archive=change(archive)),
    )
    assert doc["main"]["all"]["pairs"] == 448 and doc["confirm"]["all"]["pairs"] == 192
    store("Pares287.json", doc)
    print("640 parejas lentas verificadas")
