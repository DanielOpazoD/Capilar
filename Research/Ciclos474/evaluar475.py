"""Auditoría exploratoria en las 88 manos históricas de 472. Nada de 478."""

import json
from collections import Counter
from pathlib import Path
import numpy as np
from oculto475 import predict

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "Ciclos468"
CACHE = HERE.parents[1] / "build/ciclos468"


def observations():
    tags = [
        ("examen", "Evaluacion472"),
        ("replica", "Evaluacion472"),
        ("extra", "Extra472"),
        ("confirmacion", "Confirmacion472"),
    ]
    for tag, filename in tags:
        maps = json.loads((CACHE / f"superficie472{tag}.json").read_text())
        for r in map(
            json.loads, (OLD / (filename + ".jsonl")).read_text().splitlines()
        ):
            if r["tag"] != tag:
                continue
            surface = maps[r["key"]]["surface"]
            item = predict(surface)
            meta = json.loads((CACHE / f"banco/meta/{r['seed']}.json").read_text())
            m = next(v for v in meta if v["key"] == r["key"])
            assert m["sha"] == r["sha"] and m["T"] == r["T"]
            # A los 0,5 s del inicio PROGRAMADO, que puede diferir del estimado.
            hidden = m["recovery"][15] if m["recovery"] is not None else None
            yield dict(r, ref=hidden, p=item)


def auc(rows):
    a = np.array([r["p"]["late"] for r in rows if r["T"] >= 8.0])
    b = np.array([r["p"]["late"] for r in rows if r["T"] < 8.0])
    if not a.size or not b.size:
        return None
    d = a[:, None] - b[None, :]
    return float(((d > 0) + 0.5 * (d == 0)).mean())


def error(delta):
    if not len(delta):
        return None
    x = np.asarray(delta)
    return dict(
        n=len(x),
        mae=float(abs(x).mean()),
        bias=float(x.mean()),
        median=float(np.median(abs(x))),
    )


def clocks(rows):
    alive = [r for r in rows if r["T"]]
    stop = [r for r in rows if not r["T"]]
    long = [r for r in rows if r["p"]["late"] >= 0.5]
    return dict(
        available=len(rows),
        positive=len(alive),
        errors=error([r["p"]["forecast"] - r["T"] for r in alive]),
        controls=len(stop),
        stops=sum(r["case"] == "detenida" for r in stop),
        auc=auc(alive),
        prolonged=sum(r["T"] >= 8 for r in alive),
        lateTrue=sum(r["T"] is not None and r["T"] >= 8 for r in long),
        lateWrong=sum(r["T"] is not None and r["T"] < 8 for r in long),
        lateControl=sum(not r["T"] for r in long),
    )


def report(rows):
    ok = [r for r in rows if r["p"]["forecast"] is not None]
    yes = [r for r in ok if r["p"]["time"] is not None]
    active = [r for r in ok if r["T"]]
    well = [r for r in yes if r["p"]["score"] >= 0.25]
    spatial = [
        r
        for r in yes
        if r["p"]["disagreement"] is not None and r["p"]["disagreement"] <= 0.05
    ]
    both = [r for r in yes if r["T"] and r["regional"]["time"] is not None]
    return dict(
        files=len(rows),
        positives=sum(bool(r["T"]) for r in rows),
        prolonged=sum(bool(r["T"]) and r["T"] >= 8 for r in rows),
        reasons=dict(Counter(r["p"]["reason"] for r in rows)),
        raw=clocks(ok),
        clock=clocks(yes),
        quality=clocks(well),
        gradient=clocks(spatial),
        hidden=error([r["p"]["hidden"] - r["ref"] for r in active]),
        ignored=error([-r["ref"] for r in active]),
        bounds=sum(
            1 - 1 / r["p"]["gainLow"] <= r["ref"] <= 1 - 1 / r["p"]["gainHigh"]
            for r in active
        ),
        shared469=error([r["regional"]["time"] - r["T"] for r in both]),
        shared475=error([r["p"]["time"] - r["T"] for r in both]),
    )


def main():
    rows = list(observations())
    assert len(rows) == 792 and len({r["seed"] for r in rows}) == 88
    groups = {"total": rows}
    for key in ["crf", "family", "glove", "neighbor", "tag"]:
        for v in sorted({r[key] for r in rows}):
            groups[key + str(v)] = [r for r in rows if r[key] == v]
    results = {k: report(v) for k, v in groups.items()}
    results["controls"] = [
        dict(
            key=r["key"], seed=r["seed"], case=r["case"], crf=r["crf"], estimate=r["p"]
        )
        for r in rows
        if not r["T"] and r["p"]["time"] is not None
    ]
    (HERE / "Resultados475.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(json.dumps(results["total"], indent=1))


if __name__ == "__main__":
    main()
