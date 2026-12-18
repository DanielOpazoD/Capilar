"""Reglas de decisión para las abstenciones. Separadas de las etiquetas y de la medición de errores."""

import numpy as np
from relevo67 import POLICY as PRIOR
from relevo67 import manifest as files67

from banco68 import HERE, sha
from inferir68 import weights

POLICY = HERE / "Politica.json"


def manifest():
    return {
        **weights(),
        **{
            k: sha(HERE / k)
            for k in (
                "Plan.md",
                "Reloj.md",
                "entrenar68.py",
                "banco68.py",
                "referencia68.py",
                "reloj68.py",
                "evidencia68.py",
                "decisiones68.py",
                "calibrar68.py",
                "puente68.py",
                "combinar68.py",
                "pesos/fusion.npz",
                "lector68.py",
            )
        },
        "previo": sha(PRIOR),
        "anterior": files67(),
    }


def time(v, rule):
    mix = rule["mix"]
    if mix == "sensor":
        return 0.75 * v["t"] + 0.25 * v["old"]
    if mix == "curva":
        return 0.60 * v["reg"] + 0.40 * v["linear"]
    if mix == "unido":
        return 0.30 * v["reg"] + 0.35 * v["linear"] + 0.20 * v["old"] + 0.15 * v["t"]
    raise ValueError("Combinación desconocida")


def ready(v):
    return (
        v is not None
        and v["vis"] > 0.57
        and v["jump"] < 3.4
        and v["early"] > 4.5
        and v["clip"] < 0.30
        and v["present"] > 0.85
        and v["lag"] > 0.5
        and 0.8 < v["t"] < 9.1
        and v["t"] < v["at"] - v["start"] - 0.45
    )


def scores(v):
    # Puntuaciones técnicas internas. No se interpretan como probabilidades calibradas.
    def lp(x):
        return float(
            np.log(np.clip(x, 1.0e-6, 1.0 - 1.0e-6) / (1.0 - np.clip(x, 1.0e-6, 1.0 - 1.0e-6)))
        )

    neural = lp(v["p"])
    weak = lp(v["minimum"])
    legacy = lp(v["previous"])
    witness = lp(v["prob"])
    color = (0.075 - v["end"]) * 13.0 + (0.065 - v["local"]) * 22.0 + 0.75 * (v["agree"] - 0.6)
    second = (0.070 - v["remain"]) * 35.0
    spread = v["spread"] + 0.5 * abs(v["diff"]) + v["quiet"] * 8.0
    return dict(
        neural=neural,
        context=0.48 * neural + 0.22 * weak + 0.18 * legacy + 0.42 * witness,
        contextRGB=0.4 * neural
        + 0.2 * weak
        + 0.25 * legacy
        + 0.5 * witness
        + 0.45 * color
        - 0.42 * spread,
        consensus=0.4 * neural + 0.25 * legacy + 0.52 * witness + 0.3 * second - 0.25 * spread,
        robust=0.6 * neural + 0.4 * weak,
        dual=0.6 * neural + 0.4 * legacy,
        optical=0.48 * neural + 0.22 * weak + 0.3 * legacy + 0.66 * color - 0.45 * spread,
        state=0.48 * neural + 0.15 * weak + 0.27 * legacy + 0.65 * second + 0.53 * color - 0.5 * spread,
        late=0.5 * neural + 0.2 * weak + 0.3 * legacy + color + 3.0 * v["recent"] - 0.33 * spread,
    )


def proposal(votes, rule):
    if not all(ready(v) for v in votes):
        return None
    stamps = [time(v, rule) for v in votes]
    if np.ptp(stamps) > 0.50:
        return None
    if max(v["at"] for v in votes) - votes[0]["start"] > 9.97:
        return None
    if min(stamps) < 1.0 or max(stamps) > 9.08:
        return None
    if any(
        v["spread"] > rule["spread"]
        or abs(v["diff"]) > rule["diff"]
        or v["end"] > rule["end"]
        or v["local"] > rule["local"]
        or v["minimum"] < rule["minimum"]
        or v["previous"] < rule["previous"]
        or v["prob"] < rule.get("conf", 0.0)
        or v["agree"] < rule["agree"]
        for v in votes
    ):
        return None
    return dict(
        onset=votes[0]["start"],
        at=max(v["at"] for v in votes),
        t90=stamps[0],
        score=min(scores(v)[rule["method"]] for v in votes),
    )


def apply(prev, votes, rule):
    if prev is not None:
        return prev
    e = proposal(votes, rule)
    if e is None or e["score"] <= rule["above"]:
        return None
    return {k: e[k] for k in ("onset", "at", "t90")}
