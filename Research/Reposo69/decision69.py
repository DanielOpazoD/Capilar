"""Una cifra solo después de una abstención. La incertidumbre es una escala técnica, no una probabilidad."""

import json

import numpy as np
from capas66 import sha
from inferir67 import fingerprint
from inferir68 import weights
from relevo67 import POLICY as PRIOR
from relevo67 import manifest as registry

from banco69 import HERE
from cromatico69 import consistent

POLICY = HERE / "Politica.json"


def manifest():
    return dict(
        tracker=fingerprint(),
        optics=weights(),
        baseline=registry(),
        policy=sha(PRIOR),
        files={
            n: sha(HERE / n)
            for n in (
                "Plan.md",
                "Retos.md",
                "cromatico69.py",
                "banco69.py",
                "reposo69.py",
                "muestras69.py",
                "paquete69.py",
                "red69.py",
                "entrenar69.py",
                "Entrenamiento.json",
                "inferir69.py",
                "decision69.py",
                "calibrar69.py",
                "banco_lectura69.py",
                "lector69.py",
                "pesos/color0.npz",
                "pesos/color1.npz",
                "pesos/color2.npz",
            )
        },
    )


def checked():
    p = json.loads(POLICY.read_text())
    if manifest() != p["sources"]:
        raise ValueError("Cambió el modelo o el protocolo de decisión.")
    return p


def describe(v):
    z, t, s, end, early, local, disp = np.asarray(v["models"]).T
    center = float(np.median(t))
    return dict(
        t90=center,
        uncertainty=float(np.median(s) + np.std(t)),
        spread=float(np.ptp(t)),
        latest=float(t.max()),
        logit=float(z.mean()),
        worst=float(z.min()),
        late=float(end.mean()),
        initial=float(early.mean()),
        last=float(local.mean()),
        variation=float(disp.mean()),
        score=float(0.75 * z.mean() + 0.25 * z.min()),
    )


def screen(v, a):
    if v["interrupted"]:
        return "posible recontacto"
    if a["latest"] > 9.90 - 0.45:
        return "plazo insuficiente"
    if v["clip"] > 0.18 or v["visible"] < 0.82 or v["stable"] > 2.5:
        return "calidad de imagen"
    if abs(v["delta"]) > 0.24 or v["support"] < 12:
        return "registro inestable"
    if not 0.75 < a["t90"] < 9.45 or a["spread"] > 1.5 or a["uncertainty"] > 1.25:
        return "tiempos discordantes"
    if v["drop"] < 0.095 or v["regions"] < 8 or a["initial"] < 0.13:
        return "cambio débil"
    if not consistent(v["witness"]):
        return "reposo y cola discordantes"
    if a["late"] >= 0.10 or a["last"] >= 0.11:
        return "recuperación sin confirmar"
    return None


def decide(v, policy):
    if v is None:
        return None, "sin seguimiento"
    a = describe(v)
    why = screen(v, a)
    if why:
        return None, why
    if not policy["enabled"] or a["score"] <= policy["threshold"]:
        return None, "margen insuficiente"
    return dict(
        t90=a["t90"], onset=v["start"], at=v["start"] + 9.90, uncertainty=a["uncertainty"]
    ), "candidato"


def apply(prev, v, policy):
    if prev is not None:
        return prev
    return decide(v, policy)[0]
