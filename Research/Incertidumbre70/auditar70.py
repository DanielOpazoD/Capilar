"""Comprobar el libro de decisiones tras la evaluación sin volver a seleccionar umbrales."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r70"


def read(p):
    return json.loads(p.read_text())


def describe(values):
    a = np.asarray(values)
    return dict(
        n=len(a), median=float(np.median(a)), p95=float(np.quantile(a, 0.95)), max=float(a.max())
    )


def check():
    with (HERE / "Decisiones.csv").open() as f:
        rows = list(csv.DictReader(f))
    r = read(HERE / "Resultados.json")["report"]
    assert len({x["id"] for x in rows}) == len(rows)
    controls = Counter()
    for row in rows:
        if row["t90_69B"]:
            assert row["t90_70"] == row["t90_69B"] and row["agrega"] == "0"
        if row["agrega"] == "1":
            assert row["t90_70"] and not row["t90_69B"]
        if not row["t90_real"]:
            controls[row["grupo"]] += 1
            assert bool(row["t90_70"]) == bool(int(row["fp_actual"]))
        if row["error_s"]:
            assert (
                abs(abs(float(row["t90_70"]) - float(row["t90_real"])) - float(row["error_s"]))
                < 0.000003
            )
    high = {}
    quality = {}
    for name in ("examen", "replica"):
        readings = [q for q in rows if q["grupo"] == name]
        track = read(ROOT / "puntos" / name / "index.json")["rows"]
        meta = read(ROOT / (name + ".json"))
        dist = []
        clock = []
        groups = Counter()
        for q, o, v in zip(readings, track, meta, strict=True):
            assert q["id"] == o["key"] == v["key"]
            if q["fp_actual"] == "1":
                groups["previo " + v["case"] if q["fp_previo"] == "1" else "nuevo " + v["case"]] += 1
            if o["nuevo"] != "ok":
                groups[o["nuevo"]] += 1
                continue
            err = float(np.linalg.norm(np.asarray(o["origin"]) - v["xy"][0]))
            offset = o["start"] - v["start"]
            dist.append(err)
            clock.append(abs(offset))
            if q["veredicto_70"] == "propuesta":
                high[q["id"]] = dict(
                    center=err,
                    shift=offset,
                    glove=v["glove"],
                    fingers=v["fingers"],
                    group=name,
                    law=v["law"],
                    added=q["agrega"] == "1",
                    pressure=v["pressure"],
                )
        quality[name] = dict(
            center=describe(dist),
            moreThan5px=sum(v > 5 for v in dist),
            start=describe(clock),
            reasons=groups,
        )
    assert len(rows) == sum(r[k]["new"]["total"] for k in set(x["grupo"] for x in rows))
    assert len(high) == r["total"]["candidate"]["valid"] + r["total"]["candidate"]["fp"]
    summary = dict(
        rows=len(rows),
        unique=True,
        controls=sum(controls.values()),
        newFP=sum(a["fp_actual"] == "1" and a["fp_previo"] == "0" for a in rows),
        unchanged=sum(bool(a["t90_69B"]) for a in rows),
        proposals=high,
        quality=quality,
    )
    (HERE / "Auditoria.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(summary)


if __name__ == "__main__":
    check()
