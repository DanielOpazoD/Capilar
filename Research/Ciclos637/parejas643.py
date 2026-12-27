"""Diagnóstico posterior. Cada par comparte la historia inicial del simulador."""

import csv
from pathlib import Path

import numpy as np

from banco637 import CAMERAS, CONFIRM, EXAM, WORK, cached, rows
from fusion639 import fuse


def rank(left, right):
    delta = left - right
    if not np.isfinite(delta).all():
        raise ValueError("Pareja incompleta")
    if not len(delta):
        return None
    return 100 * float(np.mean((delta > 0) + 0.5 * (delta == 0)))


def scores(bank):
    a, f, g = cached(bank)
    with np.load(WORK / (bank + "_638.npz")) as raw:
        h = dict(raw)
    d = fuse(a, f, g, h)
    data = rows(bank)
    labels = np.array([r["caso"] for r in data])
    left = np.flatnonzero(labels == "llega")
    right = np.flatnonzero(labels == "mixta")
    if len(left) != len(data) // 8 or len(left) != len(right):
        raise ValueError("Familias incompletas")
    if any(
        data[i]["grupo"] != data[j]["grupo"] for i, j in zip(left, right, strict=True)
    ):
        raise ValueError("Emparejamiento incorrecto")
    mask = d["valid"][left] & d["valid"][right]
    vectors = {
        "acuerdo_relojes": -abs(f["t"] - g["t"]),
        "residuo631": -g["rest"],
        "residuo638": -h["rest"],
        "cola638": -h["tail"],
        "preferencia639": d["vote"],
        "mixta639": -d["mixed"],
        "llegada639": d["score"],
    }
    origin = np.array([data[i]["origen"] for i in left])
    return [
        (
            source,
            int((origin == source).sum()),
            np.column_stack(
                [
                    x[ix[mask & (origin == source)]]
                    for ix in [left, right]
                    for x in vectors.values()
                ]
            ),
            list(vectors),
        )
        for source in ("general", "otrasLuces", "copias")
    ]


def compare(splits, exposure):
    replicas = [scores(s + exposure) for s in splits]
    for samples in zip(*replicas, strict=True):
        source, _, _, names = samples[0]
        pair = np.concatenate([d[2] for d in samples])
        result = {
            "exposicion": exposure,
            "origen": source,
            "pares": sum(t[1] for t in samples),
            "comparables": len(pair),
        }
        for i, name in enumerate(names):
            result[name] = rank(pair[:, i], pair[:, i + len(names)])
        yield result


def write(dest):
    summaries = []
    for stage, series in ((642, EXAM), (643, CONFIRM)):
        for c in CAMERAS:
            for row in compare(series, c):
                summaries.append({"etapa": stage, **row})
    with Path(dest).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summaries)


if __name__ == "__main__":
    write(WORK / "Parejas643.csv")
