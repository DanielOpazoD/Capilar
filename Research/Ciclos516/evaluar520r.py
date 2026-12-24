"""Prueba independiente de la variante sin revisión. Examen 520 intacto."""

import csv, json, sys
from hashlib import sha256
import numpy as np
import torch
from rutas520 import HERE
from lector520 import verify
from lector520r import read as reader

from metricas520 import measures, groups, criteria, deltas, type_error, reproducibility
from evaluar520 import ARCHIVE, label

INPUT = HERE / "Entradas520R.npz"


def save():
    from banco520r import b
    from extraer520r import DEST

    fields = "key seed sha case crf T start family motion light glove neighbor contrast limit".split()
    meta = []
    features = []
    tensor = []
    for tag in ("examen", "replica", "extra"):
        for seed in b.GROUPS[tag]:
            for r in b.validate(seed):
                meta.append(dict(tag=tag, **{k: r[k] for k in fields}))
                with np.load(DEST / (r["key"] + ".npz"), allow_pickle=False) as archive:
                    assert archive["sha"].item() == r["sha"]
                    features.append(archive["features"].item())
                    x = archive["x"]
                    tensor.append(x if x.size else np.zeros((19, 372), dtype="f"))
                    assert bool(x.size) == ("reject" not in json.loads(features[-1]))
    assert len(meta) == len(tensor) == 216
    np.savez_compressed(
        INPUT,
        x=np.stack(tensor),
        meta=json.dumps(meta, allow_nan=False),
        features=json.dumps(features, ensure_ascii=False),
    )


def read():
    verify(True)
    for line in (HERE / "Replica520R.sha256").read_text().splitlines():
        h, name = line.split()
        assert sha256((HERE / name).read_bytes()).hexdigest() == h
    torch.set_num_threads(1)
    with np.load(INPUT, allow_pickle=False) as z:
        rows = json.loads(z["meta"].item())
        feat = json.loads(z["features"].item())
        raw = z["x"]
    assert len(rows) == len(set(r["key"] for r in rows)) == 216
    assert {r["seed"] for r in rows} == {
        31068000 + 1000 * i + j for i in range(3) for j in range(1, 9)
    }
    for k in ["seed", "key", "sha"]:
        past = {json.loads(line)[k] for line in ARCHIVE.read_text().splitlines()}
        assert past.isdisjoint(r[k] for r in rows)
    for r, f, x in zip(rows, feat, raw, strict=True):
        signals = json.loads(f)
        q = reader(signals, None if "reject" in signals else x)
        r.update({"496": q["496"], "520": q["520R"], "why": q["why"]})
    return rows


def report(rows):
    g = groups(rows)
    assert [
        len(g[k]) for k in ("total", "llegadas", "control", "objetivo", "inferior")
    ] == [216, 72, 144, 27, 27]
    methods = ("496", "520")
    table = {
        name: {k: measures(g[name], k) for k in methods}
        for name in (
            "total",
            "control",
            "inferior",
            "objetivo",
            "rapido",
            "lento",
            "familia_weibull",
            "familia_doble",
            "examen",
            "replica",
            "extra",
        )
    }
    gates = criteria(table)
    for s in table.values():
        s["520R"] = s.pop("520")
    with (HERE / "Comparacion520R.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        keys = "tag seed key sha family crf case T".split()
        w.writerow([*keys, "496", "520R", "error496", "error520R", "motivo"])
        for r in rows:
            w.writerow(
                [
                    *[r[k] for k in keys],
                    label(r["496"]),
                    label(r["520"]),
                    type_error(r, "496"),
                    type_error(r, "520"),
                    r["why"],
                ]
            )
    data = dict(
        method="soloNuevas",
        sha=sha256(INPUT.read_bytes()).hexdigest(),
        passed=all(gates.values()),
        criteria=gates,
        groups=table,
        delta=deltas(g["llegadas"], "520"),
        hands={
            "496": reproducibility(rows, "496"),
            "520R": reproducibility(rows, "520"),
        },
    )
    (HERE / "Resultados520R.json").write_text(
        json.dumps(data, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(gates)
    for r in rows:
        if r["496"] != r["520"]:
            print(r["seed"], r["crf"], r["T"], label(r["520"]), type_error(r, "520"))
    for k, b in table["total"].items():
        print(
            k,
            *(b[v] for v in ("anyPositive", "useful", "controlFP", "alarma", "corta")),
        )


if __name__ == "__main__":
    if "--extraer" in sys.argv:
        save()
    report(read())
