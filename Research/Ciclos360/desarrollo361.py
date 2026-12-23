"""Preparar solo las películas ya abiertas de 354 y 358R."""

import csv
import json

import numpy as np
from lector358r import revision, verify
from politica357 import config, decide
from preparar355 import digest

from observabilidad360 import HERE, PREV, B
from perfil361 import features

STAGES = {
    "Examen": "examen",
    "Replica": "replica",
    "Control": "reserva/examen",
    "Transferencia": "reserva/replica",
    "Regresion": "regresion",
    "Adicional": "adicional",
}


def base(r):
    if r["base_t"]:
        return {
            "t": float(r["base_t"]),
            "side": int(r["base_side"]),
            "at": float(r["base_at"]),
        }
    return None


def get(tag):
    with (HERE.parent / "Ciclos354" / (tag + "358R.csv")).open() as f:
        rows = list(csv.DictReader(f))
    with np.load(PREV / (STAGES[tag] + ".npz"), allow_pickle=False) as a:
        assert a["proof"].item() == digest(rows)
        z = {k: a[k] for k in a if k != "proof"}
    values, _ = features(z)
    config0 = config()
    out = []
    for r, m in zip(rows, values, strict=True):
        v, _ = decide(base(r), m, config0)
        v["revision"] = revision(v, m)
        for k in ("base", "mezcla", "revision"):
            assert bool(v[k]) == bool(r[k + "_t"])
            if v[k]:
                assert abs(v[k]["t"] - float(r[k + "_t"])) < 1e-4
        out.append(
            {
                "key": r["key"],
                "sha": r["sha"],
                "T": float(r["T"]) if r["T"] else None,
                "group": tag,
                "case": r["case"],
                "light": r["light"],
                "start": float(r["start"]),
                "seed": int(r["seed"]),
                "crf": int(r["crf"]) if r["crf"] else None,
                "m": m,
                "base": base(r),
                "old": v,
            }
        )
    return out


if __name__ == "__main__":
    verify()
    for tag in STAGES:
        out = get(tag)
        (B / (tag + ".json")).write_text(json.dumps(out, allow_nan=False))
        print(tag, len(out), flush=True)
