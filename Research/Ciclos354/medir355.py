"""Extraer predicciones por video. Los gemelos y las etiquetas quedan fuera de la inferencia."""

import csv
import json

import torch
from politica351 import integrate, prior
from red350 import ensemble

from banco354 import HERE, B
from luz355 import settings
from red355 import predict
from respaldo357 import rank_tail

HISTORY = HERE.parent / "Ciclos348"
DEVELOP = ("archivo", "ensayo", "original", "plana")
CAL = ("cal", "prevcal")
OLD = {
    "archivo": "Desarrollo",
    "ensayo": "Examen",
    "original": "Replica",
    "plana": "SinRampa",
    "regresion": "Regresion",
    "adicional": "Adicional",
}


def measurements(z, diagnostics=False):
    torch.set_num_threads(1)
    cfg = settings()
    old = ensemble(z)
    a = predict(z, cfg, diagnostics)
    more = rank_tail(z, cfg)
    for k, v in a.items():
        if k != "deficit":
            more[{"t": "clock", "late": "late8", "support": "supportNew"}.get(k, k)] = v
    info = integrate(z, dict(**old, **more))
    return info, a["deficit"]


def reference(tag, rows):
    if tag in CAL:
        return [None] * len(rows)
    if tag in OLD:
        with (HISTORY / (OLD[tag] + "352.csv")).open() as f:
            cache = {r["key"]: r for r in csv.DictReader(f)}
        assert all(cache[r["key"]]["sha"] == r["sha"] for r in rows)
        return [prior(cache[r["key"]]) for r in rows]
    assert tag in ("examen", "replica")
    out = []
    for r in rows:
        d = json.loads((B / "base" / (r["key"] + ".json")).read_text())
        assert d["sha"] == r["sha"]
        p = d["base"]
        out.append({"t": p["t90"], "side": d["side"], "at": p["at"]} if p else None)
    return out


def development(tag):
    from preparar355 import read

    assert tag in DEVELOP + CAL
    rr, z = read(tag)
    m, _ = measurements(z)
    old = reference(tag, rr)
    path = B / f"medidas-{tag}.json"
    data = [
        {
            "tag": tag,
            "seed": int(r["seed"]),
            "T": float(r["T"]) if r["T"] else None,
            "start": float(r["start"]),
            "base": o,
            "m": a,
        }
        for r, a, o in zip(rr, m, old, strict=True)
    ]
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, allow_nan=False))
    tmp.replace(path)
    print(tag, len(data), flush=True)


if __name__ == "__main__":
    for tag in DEVELOP + CAL:
        development(tag)
