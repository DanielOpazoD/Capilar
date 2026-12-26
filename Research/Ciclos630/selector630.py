"""Segunda lectura de los relojes de 629. Cada fila describe una sola toma."""

import json
from functools import lru_cache
from pathlib import Path

import decision628
import numpy as np
from fusion625 import estimate, predictors

MODES = ("630T", "630S")
WEIGHTS = Path(__file__).with_name("PesosSelector630.json")
# En 621, b = NaN representa una abstención y no una medición incompleta.
A = (
    "b",
    "clock",
    "before",
    "rank",
    "t",
    "s",
    "v",
    "score",
    "mixed",
    "amp",
    "oldTime",
    "sd",
    "est",
    "minSupport",
    "support",
    "oldResidual",
    "predResidual",
    "prior",
    "spread",
    "shift",
    "motion",
    "scale",
    "oldMixed",
)
F = (
    "ok",
    "t",
    "dt",
    "scale",
    "score",
    "worst",
    "spread",
    "tissue",
    "mixed",
    "late",
    "adaptive",
    "rest",
    "phaseDev",
    "first",
    "end",
    "remain",
    "strength",
    "tissueU",
    "envU",
    "camU",
    "mismatch",
    "closure",
    "envPower",
    "envNear",
    "camPower",
    "camNear",
    "camDrift",
    "peak",
    "mode",
)


def design(a, f):
    """Recuperar la dirección de las discrepancias que la fusión previa tomaba en valor absoluto."""
    d, r = estimate(a, f)
    t, _, x = predictors(a, f)
    return np.column_stack(
        [
            x,
            r,
            d,
            t - d,
            f["t"] - d,
            a["est"] - d,
            a["oldTime"] - d,
            a["t"] - d,
            f["mode"] - d,
            f["remain"] - a["prior"],
            f["rest"] - f["remain"],
            f["end"] * f["first"],
        ]
    )


@lru_cache(maxsize=1)
def parameters():
    record = json.loads(WEIGHTS.read_bytes())
    if record["version"] != "630S" or record["columnas"] != 64:
        raise ValueError("Pesos incompatibles con el selector 630")

    def trees(group):
        return (
            float(group["base"]),
            int(group["depth"]),
            *(np.asarray(group[k], dtype=np.int32) for k in ("root", "feat", "l", "r")),
            np.asarray(group["cut"]),
        )

    nets = [
        tuple(np.asarray(x, dtype=np.float64) for x in net) for net in record["redes"]
    ]
    return trees(record["lectura"]), trees(record["sesgo"]), nets


def _walk(x, tree):
    """Cada columna visita un árbol. Las hojas se apuntan a sí mismas."""
    base, depth, root, feat, left, right, cut = tree
    rows = np.arange(len(x))[:, None]
    node = root
    for _ in range(depth):
        node = np.where(x[rows, feat[node]] <= cut[node], left[node], right[node])
    return base + cut[node].sum(axis=1)


def _residual(x, net):
    mu, scale, w1, b1, w2, b2, w3, b3 = net

    def silu(y):
        return y / (1.0 + np.exp(-y.clip(-100.0, 100.0)))

    x = ((x - mu) / scale).clip(-5.0, 5.0)
    h1 = silu(x @ w1.T + b1)
    h2 = silu(h1 @ w2.T + b2)
    return 0.12 * (h2 @ w3.T + b3)[:, 0]


def refine(x):
    """El clasificador puntúa la existencia de T90. El otro ajuste solo corrige el reloj."""
    classifier, timing, nets = parameters()
    u = _walk(x, classifier)
    delta = 0.55 * _walk(x, timing)
    delta += 0.45 * np.mean([_residual(x, model) for model in nets], axis=0)
    return u, delta.clip(-0.22, 0.22)


def _select(a, f, base, u, delta, mode):
    d, r = estimate(a, f)
    t = d + delta
    # No acumular predicciones corregidas en el borde de 8 s ni retirar un
    # resultado admisible solo porque su ajuste temporal excedería la ventana.
    existing = np.isfinite(base)
    adjusted = np.where((t > 0) & (t <= 8), t, base)
    if mode == "630T":
        return np.where(existing, adjusted, np.nan)
    veto = (u < -0.75) | ((u < -0.4) & (d >= 7.5) & (f["late"] > 0))
    rescue = (
        ~existing
        & np.isnan(a["b"])
        & (d > 0)
        & (d < 7.85)
        & (t > 0)
        & (t < 7.85)
        & (u > 4.75)
        & (r > 2.4)
        & (f["worst"] > 2)
        & (a["prior"] > 0)
        & (a["prior"] < 0.10)
        & (f["remain"] > 0)
        & (f["remain"] < 0.10)
        & (abs(f["t"] - d) < 0.18)
        & (abs(a["oldResidual"] - f["remain"]) < 0.03)
        & (abs(a["predResidual"] - a["prior"]) < 0.03)
    )
    return np.where((existing & ~veto) | rescue, adjusted, np.nan)


def _inputs(a, f):
    # La lectura nunca consume los metadatos, las etiquetas ni la otra exposición.
    a = {k: np.asarray(a[k]) for k in A}
    f = {k: np.asarray(f[k]) for k in F}
    valid = a["v"]
    if valid.ndim != 1 or valid.dtype.kind != "b" or f["ok"].dtype.kind != "b":
        raise ValueError("Se requieren vectores de validez booleanos")
    good = valid.copy()
    for key, x in (*a.items(), *f.items()):
        if x.shape != valid.shape:
            raise ValueError("Distinto número de tomas")
        if key != "b":
            good &= np.isfinite(x)
    good &= ~np.isinf(a["b"]) & f["ok"]
    return a, f, good


def read(a, f, mode="630S"):
    if mode not in MODES:
        raise ValueError("Selector desconocido")
    a, f, good = _inputs(a, f)
    out = np.full(len(good), np.nan)
    ids = np.flatnonzero(good)
    for start in range(0, len(ids), 512):
        idx = ids[start : start + 512]
        aa = {k: v[idx] for k, v in a.items()}
        ff = {k: v[idx] for k, v in f.items()}
        with np.errstate(over="ignore", invalid="ignore"):
            base = decision628.read(aa, ff, "629")
            x = design(aa, ff)
            u, delta = refine(x)
            t = _select(aa, ff, base, u, delta, mode)
        safe = (
            np.isfinite(x).all(axis=1)
            & np.isfinite(u)
            & np.isfinite(delta)
            & (t > 0)
            & (t <= 8)
        )
        out[idx] = np.where(safe, t, np.nan)
    return out
