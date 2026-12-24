"""Contrastar el voto regional y el reloj óptico con la decisión de 424."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos429.json"
OPTICAL = [
    "actual",
    "floor",
    "sigma",
    "disagreement",
    "referenceNoise",
    "rising",
    "speed",
    "end",
    "diff",
    "span",
    "directa",
    "clock",
    "before8",
    "after8",
    "quality",
    "step",
]
NETWORK = [
    "weakEvent",
    "zoneVote",
    "zoneSD",
    "gapEnd",
    "gapSD",
    "anchored",
    "median",
    "spread",
    "clockEffect",
]


def features(m, prev, q, a, rival, loss, shared):
    values = [
        *(m[k] for k in OPTICAL),
        *(a[k] for k in NETWORK),
        rival,
        loss,
        shared,
        prev["median"],
        q["info"],
        q["correction"],
        abs(m["disagreement"]),
        abs(m["clock"] - m["directa"]),
        abs(m["green"] - m["blue"]),
        abs(m["central"] - m["edge"]),
        a["anchored"] - m["clock"],
        a["median"] - m["t"],
        a["weakEvent"] - shared,
        a["weakEvent"] - a["zoneVote"],
        abs(m["speed"]),
    ]
    result = np.asarray(values, dtype=np.float64)
    if not np.isfinite(result).all():
        raise ValueError("Se requieren señales ópticas finitas")
    return result


def basis(x, location, scale):
    z = ((x - location) / scale).clip(-3, 3)
    # Transición suave de las pendientes entre los contextos rápido y lento.
    f = (4.5 - x[..., OPTICAL.index("clock")]).clip(-1, 1)
    return np.concatenate((z, z * f[..., None]), axis=-1)


@lru_cache(maxsize=1)
def weights():
    params = json.loads(FILE.read_text())
    return tuple(
        np.asarray(params[k], dtype=float) for k in ("location", "scale", "coef")
    )


def score(x, params):
    location, scale, coef = params
    z = basis(x, location, scale)
    eta = z @ coef[1:] + coef[0]
    return 1 / (1 + np.exp(-eta.clip(-35, 35)))


def decide(prior, m, q, a, shared, cross):
    # Una lectura de zonas baja por sí sola también es frecuente en eventos rápidos.
    clock = m["clock"]
    veto = clock >= 5 and m["actual"] > 0.25 and a["zoneVote"] < 0.35 and shared < 0.5
    old, current = prior["prev418"], prior["prev424"]
    time = None
    rescue = extra = False
    if current:
        if current["side"] == -1 and 0 < clock < 5 and current["t"] < 5:
            time = (clock + current["t"]) / 2
    elif not veto:
        # Verificar en ambos escenarios lumínicos el déficit final y contrastar las referencias.
        if (
            old
            and old["side"] == -1
            and 0 < clock < 5
            and old["t"] < 5
            and abs(clock - old["t"]) <= 1.25
            and abs(m["disagreement"]) < 1
            and m["after8"] < 0.07
            and q["info"] >= 0.6
            and cross >= 0.45
        ):
            rescue = True
            time = (clock + old["t"]) / 2
        elif (
            cross >= 0.875
            and 0 < clock < 7.5
            and m["quality"] >= 0.25
            and a["p8"] < 0.20
            and a["median"] < 7.5
            and a["gapEnd"] + a["gapSD"] < -2
            and a["weakEvent"] >= 0.75
            and q["info"] >= 0.6
        ):
            value = (
                (clock + m["t"]) / 2 if clock < 5 else (a["before"] + a["anchored"]) / 2
            )
            if 0 < value < 8:
                extra = True
                time = value
    return {
        "veto": bool(veto),
        "rescue": rescue,
        "extra": extra,
        "cross": float(cross),
        "time": float(time) if time is not None else None,
    }


def assess(prior, m, prev, q, a, rival, loss, shared):
    """Una toma. prev usa 418, a usa el conjunto completo de 424."""
    if not m["valid"] or a.get("zoneVote") is None:
        return {
            "veto": True,
            "rescue": False,
            "extra": False,
            "cross": 0.0,
            "time": None,
        }
    x = features(m, prev, q, a, rival, loss, shared)
    return decide(prior, m, q, a, shared, score(x, weights()))
