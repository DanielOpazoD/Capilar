"""Política retrospectiva de tres horizontes y revisión de la propuesta de T90."""

import numpy as np
from functools import lru_cache
from rutas234 import ROOT, read
from aprendizaje237 import estimate
from caracteristicas237 import features


def horizon(a, z, mode="adaptive"):
    # Evidencia local sobre la recuperación en contraste con una parada.
    # No usa el resultado de una ventana futura para elegir una anterior.
    eligible = a["valid"]
    if mode == "adaptive":
        strong = z[:, 0] > 0.55
        sustained = (z[:, 1] > 0.05) & (z[:, 0] > -0.4)
        i = np.where(strong, 0, np.where(sustained, 1, 2))
    else:
        i = np.full(len(z), int(mode))
    rows = np.arange(len(i))
    return np.where(eligible[rows, i], i, -1), z[rows, i]


def support(a, z):
    # Puntuación continua. Las fuentes comparten los fotogramas.
    return (
        0.30 * z[:, 3]
        + 0.25 * z[:, 4]
        + 0.25 * a["prior"]
        + 0.20 * a["risk"].clip(0, 7)
    )


def quality(a, z):
    return (
        0.45 * z[:, 8]
        + 0.25 * a["accuracy"]
        + 0.30 / (1 + np.exp(-z[:, 5].clip(-20, 20)))
    )


def checks(a, z, mode="adaptive"):
    k, e = horizon(a, z, mode)
    safety = support(a, z)
    stop = (a["near"] > 0.20) & (a["tail"] > 0.10) & (z[:, 4] < 3.0) & (e < 0)
    # La revisión de los admitidos requiere varias señales simultáneas de detención.
    base = a["c"] & ~stop
    confirmation = (k >= 0) & (e > -0.25)
    guard = (
        (~a["c"])
        & confirmation
        & (a["prior"] > 1.8)
        & (a["risk"] > 2.5)
        & (a["near"] < 0.15)
        & (a["tail"] < 0.125)
        & (z[:, 4] > 2.6)
        & (z[:, 3] > 2.8)
        & (a["delay"] < 0.32)
    )
    return dict(
        k=k, score=e, base=base, guard=guard, quality=quality(a, z), safety=safety
    )


def choose(a, z, u, r):
    reliable = u["guard"] & (u["safety"] > r["margin"]) & (z[:, 9] > r["wide"])
    # Contraste de los especialistas temporales y del lector anterior.
    quality = (
        (u["quality"] > r["quality"])
        & (z[:, 10] < r["mae"])
        & (a["spread"] < r["spread"])
    )
    # Solo se relaja la exigencia de concordancia de tiempos para el consenso 226.
    backup = (
        a["h"]
        & (u["quality"] > 0.74)
        & (z[:, 5] > 1.1)
        & (a["tail"] < 0.10)
        & (z[:, 4] > 3.1)
    )
    # Con mucha observación posterior, pedir una banda estrecha y escaso riesgo
    # de error grande, aunque la dispersión de los tiempos sea mayor.
    early = (
        (a["t"] < 4.5)
        & (a["tail"] < 0.105)
        & (u["quality"] > 0.84)
        & (z[:, 9] > 0.965)
        & (u["score"] > 0)
    )
    return u["base"] | (reliable & (quality | backup | early))


def timing(a, z, r):
    shift = z[:, 6] * r["linear"] + z[:, 7] * r["trees"]
    rescue = shift + (a["med"] - a["t"]) * r["mix"]
    return (
        a["t"] + np.where(a["c"], shift.clip(-0.09, 0.09), rescue.clip(-0.18, 0.18))
    ).clip(0.25, 9.9)


@lru_cache(maxsize=1)
def policy():
    return (
        read(ROOT / "Modelo237.json"),
        dict(np.load(ROOT / "Bosque237.npz", allow_pickle=False)),
        read(ROOT / "Regla238.json"),
    )


def predict(a, net):
    model, tree, r = policy()
    f = features(a, net)
    z = estimate(f, model, tree)
    u = checks(f, z)
    alternatives = np.column_stack([choose(f, z, checks(f, z, i), r) for i in range(3)])
    return choose(f, z, u, r), timing(f, z, r), u, alternatives, z
