"""Calibración en dos conjuntos anteriores por mano completa. Nunca aprende de 496."""

import json
import math
import numpy as np
from rutas496 import HERE
from functools import lru_cache

PATH = HERE / "Calibracion495.json"
LABELS = ("sin_cruce", "antes", "prolongado")


def odds(x):
    p = min(0.998, max(0.002, x))
    return math.log(p / (1 - p))


def features(r, side):
    n, c, b = r["dual"], r["clock"], r["boundary"]
    if side:
        # Evidencia de que el pulpejo todavía no había llegado al 90 %.
        return [
            1.0,
            odds(n["late"]),
            odds(c["late"]),
            odds(b["late"]),
            odds(1.0 - float(np.mean(n["at8"]))),
            n["point"] - 8.0,
        ]
    return [
        1.0,
        odds(n["event"]),
        odds(c["event"]),
        odds(b["event"]),
        odds(n["last"][0]),
        odds(1.0 - n["stop"]),
        n["advance"] * 10.0,
    ]


def fit_logit(rows, side):
    # Regularización para limitar el efecto de observaciones altamente correlacionadas.
    selected = [r for r in rows if r["valid"] and (not side or r["T"])]
    x = np.array([features(r, side) for r in selected])
    y = np.array([int(r["T"] >= 8 if side else bool(r["T"])) for r in selected])
    coef = np.zeros(x.shape[1])
    reg = np.eye(len(coef)) * 6
    reg[0, 0] = 0.05
    for _ in range(35):
        p = 1 / (1 + np.exp(-np.clip(x @ coef, -30, 30)))
        der = x.T @ (p - y) + reg @ coef
        step = np.linalg.solve(x.T @ (x * (p * (1 - p))[:, None]) + reg, der)
        coef -= step
        if np.max(abs(step)) < 1e-9:
            break
    return coef.tolist()


def probabilities(r, params):
    def p(side):
        logit = sum(
            u * v
            for u, v in zip(
                features(r, side), params["side" if side else "event"], strict=True
            )
        )
        return 1.0 / (1 + math.exp(-max(-30, min(logit, 30))))

    event, late = p(False), p(True)
    return event, late, [1 - event, event * (1 - late), event * late]


def order(errors, coverage):
    if not errors:
        raise ValueError("Faltan manos")
    k = math.ceil((len(errors) + 1) * coverage)
    if k > len(errors):
        raise ValueError("Se necesitan más manos para este nivel")
    return sorted(errors)[k - 1]


def fit(rows):
    a = [r for r in rows if r["tag"] in ("desarrollo", "examen")]
    b = [r for r in rows if r["tag"] in ("replica", "extra")]
    u, v = ({r["seed"] for r in sub} for sub in [a, b])
    if (
        len(u) != 48
        or len(v) != 64
        or u & v
        or min(u | v) < 31041001
        or max(u | v) > 31044032
    ):
        raise ValueError("No se admite modificar las particiones de calibración")
    params = dict(
        event=fit_logit(a, False),
        side=fit_logit(a, True),
        fit=sorted(u),
        calibrate=sorted(v),
    )
    # Una mano es un grupo. El máximo protege el conjunto de codificaciones, no solo su media.
    bins = [{} for _ in range(3)]
    err = {}
    for r in b:
        if not r["valid"]:
            continue
        _, _, p = probabilities(r, params)
        t = r["T"]
        k = 0 if not t else 1 + int(t >= 8)
        i = r["seed"]
        bins[k][i] = max(bins[k].get(i, 0.0), 1.0 - p[k])
        if t:
            n = r["dual"]
            err[i] = max(err.get(i, 0.0), n["q10"] - t, t - n["q90"])
    params.update(
        classN=list(map(len, bins)),
        limits=[order(list(g.values()), 0.9) for g in bins],
        margin=order(list(err.values()), 0.8),
        intervalN=len(err),
    )
    return params


@lru_cache
def load():
    return json.loads(PATH.read_text())


def predict(r, params=None):
    params = params or load()
    if not r["valid"]:
        return dict(event=None, late=None, options=list(LABELS), low=None, high=None)
    event, late, p = probabilities(r, params)
    labels = [s for j, s in enumerate(LABELS) if 1.0 - p[j] <= params["limits"][j]]
    n = r["dual"]
    return dict(
        event=event,
        late=late,
        options=labels,
        low=max(0.0, n["q10"] - params["margin"]),
        high=min(10.0, n["q90"] + params["margin"]),
    )
