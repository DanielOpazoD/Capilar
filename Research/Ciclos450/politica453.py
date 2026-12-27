"""Decisión por video con corrección temporal limitada. Sin metadatos del simulador."""

import json
from functools import lru_cache
from pathlib import Path
from statistics import median

FIELDS = (
    "448",
    "net",
    "new",
    "opt",
    "valid",
    "origin",
    "median",
    "time435",
    "time438",
    "time441",
    "before435",
    "gapEnd",
    "quality",
    "lost434",
    "loss417",
    "cross433",
    "cross438",
    "cross441",
    "zoneSD",
    "spread",
    "gap8",
    "anchorSD",
)
CLOCK = Path(__file__).with_name("Reloj453.json")


def extract(row):
    return {k: row[k] for k in FIELDS}


def base(r):
    if r["448"]:
        return r["448"]["t"]
    n = r["new"]
    return median(
        [n["time"], n["pairedTime"], r["net"]["time"], r["median"], r["time435"]]
    )


def features(r):
    t = base(r)
    old, n = r["net"], r["new"]
    return [
        t,
        r["quality"],
        r["opt"],
        r["gapEnd"],
        r["zoneSD"],
        r["spread"],
        r["anchorSD"],
        r["gap8"],
        *(r[k] - t for k in ["median", "time435", "time438", "time441", "before435"]),
        *(old[k] - t for k in ["time", "trace", "before"]),
        *(n[k] - t for k in ["time", "mean", "window", "pairedTime", "contrastTime"]),
        *(
            n[k]
            for k in ["mass", "dev", "cross", "gain", "after", "late", "p8", "quality"]
        ),
        float(not r["448"]),
    ]


@lru_cache
def clock():
    return json.loads(CLOCK.read_text())


def correction(r, model):
    x = features(r)
    return model["b"] + sum(
        w * max(-3, min(3, (a - c) / d))
        for a, c, d, w in zip(
            x, model["center"], model["scale"], model["weights"], strict=True
        )
    )


def reader(row, model=None, adjust=0.5, expand=True, veto=True, cut=0.80, strict=0.875):
    r = extract(row)
    if not r["valid"]:
        return None, "sin seguimiento"
    prior = r["448"]
    n = r["new"]
    if prior and prior["side"] == 1:
        return prior, "prolongado previo"
    if veto and prior and prior["t"] >= 7 and (n["late"] >= 0.3 or r["gap8"] >= -1):
        return None, "riesgo de prolongación"
    if r["opt"] is None:
        return prior, "sin índice óptico"
    if not prior:
        if not expand or r["opt"] >= 0.5:
            return None, "sin ampliación por compresión"
        if r["quality"] < 0.10 or r["lost434"] > 0.20 or r["loss417"] > 0.50:
            return None, "registro insuficiente"
        floor = min(n["cross"], n["end"], r["net"]["cross"])
        support = r["cross441"] >= 0.90 and min(r["cross433"], r["cross438"]) > 0.65
        if (
            floor < (cut if support else strict)
            or n["gain"] <= 0.63
            or r["gapEnd"] >= -1.5
        ):
            return None, "avance incierto"
        if (
            n["late"] > 0.25
            or r["gap8"] >= -1.25
            or r["median"] >= 8
            or not 5 <= base(r) < 7.8
        ):
            return None, "frontera incierta"
    t = base(r)
    if adjust:
        shift = correction(r, model if model is not None else clock())
        t += adjust * max(-0.5, min(0.5, shift))
    if not 0 < t < 8:
        return prior, "frontera protegida"
    return dict(t=t, side=-1, at=max(prior["at"] if prior else 0, r["origin"] + 9.9)), (
        "reloj corregido" if prior else "cruce corroborado"
    )
