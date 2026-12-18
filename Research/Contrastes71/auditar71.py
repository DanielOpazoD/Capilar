"""Reconstruir recuentos desde el CSV y comprobar cada decisión histórica conservada."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r71"


def read(path):
    return json.loads(path.read_text())


def metrics(data):
    hits = [float(r["error_s"]) for r in data if r["error_s"]]
    return dict(
        films=len(data),
        crossings=sum(bool(r["t90_real"]) for r in data),
        old=sum(bool(r["t90_70"]) for r in data),
        valid=len(hits),
        hit=sum(x < 0.5 for x in hits),
        error=float(np.mean(hits)) if hits else None,
        priorFP=sum(int(a["fp_previo"]) for a in data),
        newFP=sum(a["fp_actual"] == "1" and a["fp_previo"] == "0" for a in data),
    )


def audit():
    with (HERE / "Decisiones.csv").open() as f:
        rows = list(csv.DictReader(f))
    report = read(HERE / "Resultados.json")["report"]
    assert len({v["id"] for v in rows}) == len(rows)
    for v in rows:
        old, new = v["t90_70"], v["t90_71"]
        assert not old or old == new and v["fp_previo"] == v["fp_actual"]
        assert (v["agrega"] == "1") == bool(new and not old)
        if not v["t90_real"]:
            assert bool(new) == bool(int(v["fp_actual"]))
        if v["error_s"]:
            assert (
                v["t90_real"]
                and abs(abs(float(new) - float(v["t90_real"])) - float(v["error_s"])) < 0.000003
            )
    for name in set(v["grupo"] for v in rows):
        actual = metrics([v for v in rows if v["grupo"] == name])
        recorded = report[name]
        for key in ("valid", "hit", "crossings"):
            assert actual[key] == recorded["new"][key]
        assert actual["newFP"] == recorded["newFP"]
    fresh = [v for v in rows if v["grupo"] in ("examen", "replica")]
    hist = [v for v in rows if v["grupo"] not in ("examen", "replica")]
    old_csv = HERE.parent / "Incertidumbre70/Decisiones.csv"
    if old_csv.exists():
        with old_csv.open() as f:
            old = {r["id"]: r for r in csv.DictReader(f)}
        assert len(old) == len(hist)
        for row in hist:
            other = old[row["id"]]
            assert row["fp_previo"] == other["fp_actual"]
            assert row["t90_70"] == other["t90_70"]
    details = []
    for name in ("examen", "replica"):
        rec = read(ROOT / "puntos" / name / "index.json")["rows"]
        sim = read(ROOT / (name + ".json"))
        for r, v in zip(sim, rec, strict=True):
            assert v["key"] == r["key"]
            if v["nuevo"] == "ok":
                assert v["before"] <= r["pre"] + 1.0e-6
                details.append(abs(r["start"] - v["start"]))
    pre = [v for v in fresh if v["modo"] != "rebote"]
    plus = [v for v in fresh if v["agrega"] == "1"]
    out = dict(
        rows=len(rows),
        unique=True,
        exactReplay=old_csv.exists(),
        all=metrics(rows),
        fresh=metrics(fresh),
        archive=metrics(hist),
        noRebound=metrics(pre),
        addedNoRebound=metrics([v for v in pre if v["agrega"] == "1"]),
        added=metrics(plus),
        addedModes=Counter(v["modo"] for v in plus),
        readable=len(details),
        onsetMedian=float(np.median(details)),
        onsetP95=float(np.quantile(details, 0.95)),
        additions=[
            dict(id=v["id"], truth=v["t90_real"], value=v["t90_71"], error=v["error_s"], mode=v["modo"])
            for v in plus
        ],
    )
    (HERE / "Auditoria.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(out["all"], out["added"], out["addedNoRebound"])


if __name__ == "__main__":
    audit()
