"""Lectura auxiliar de una toma que 636 y 641S dejaron sin cifra."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

import decision636
import decision641
import fusion639
from decision640 import quality


WEIGHTS = Path(__file__).with_name("Pesos646.json")
FIELDS = (
    "t shift oldResidual prior predResidual support minSupport oldMixed score mixed "
    "scale spread amp rank sd motion est",
    "t dt score worst spread mixed late rest phaseDev remain strength tissueU envU "
    "camU mismatch closure envPower envNear camPower camNear camDrift peak",
    "t dt sigma score worst mixed late rest remain maxRest maxDef light camera "
    "disagreement phaseU closure axis first last",
    "t dt sigma score worst mixed mixedU late post8 maxPost at8 low8 slope slopeU "
    "rest maxRest remain maxDef watch tail peak change orth strength disagreement "
    "closure sensor phaseU minTime maxTime cos",
    "t score mixed vote c u",
)


def design(a, f, g, h, d):
    """Las redes usan solo estas variables y sus contrastes dentro de la toma."""
    inputs = zip((a, f, g, h, d), FIELDS, strict=True)
    direct = [np.asarray(src[k]) for src, names in inputs for k in names.split()]
    if direct[0].ndim != 1 or any(z.shape != direct[0].shape for z in direct):
        raise ValueError("Se esperaba una fila por toma")
    ts = np.stack([a["est"], f["t"], g["t"], h["t"], d["t"]])
    res = np.stack([
        a["prior"], f["rest"], g["rest"], h["rest"],
        f["remain"], g["remain"], h["remain"],
    ])
    advance = (1 - h["at8"]) - h["rest"]
    contrasts = res[[0, 1, 2, 4, 5, 6]] - h["rest"]
    small = (
        h["peak"], h["tail"], h["watch"], h["post8"], h["rest"],
        g["rest"], h["sigma"], h["phaseU"], h["slopeU"],
    )
    return np.column_stack([
        *direct, np.std(ts, axis=0), np.std(res, axis=0),
        *(ts[:-1] - d["t"]), *contrasts, *abs(contrasts),
        advance, advance - 1.5 * h["slope"],
        h["rest"] - 0.1 * np.exp(0.3 * (d["t"] - 9.5)),
        h["peak"] - h["watch"], h["mixed"] - g["mixed"],
        g["mixed"] - f["mixed"], h["maxPost"] - h["post8"],
        h["maxDef"] - h["remain"], h["maxRest"] - h["rest"],
        h["at8"] - h["low8"], f["t"] - h["t"], g["t"] - h["t"],
        f["mixed"] - h["mixed"], h["orth"] - h["change"],
        g["score"] - h["score"], d["score"] + d["mixed"],
        g["maxRest"] - h["maxRest"], h["t"] - 7.5,
        *(np.log(0.0001 + z) for z in small),
    ])


@lru_cache(maxsize=1)
def parameters():
    data = json.loads(WEIGHTS.read_bytes())
    if (data["version"] != 646 or tuple(data["campos"]) != FIELDS
            or len(data["redes"]) != 6):
        raise ValueError("Esquema de pesos incompatible")
    return tuple(tuple(np.asarray(w, float) for w in net) for net in data["redes"])


def forward(x, net):
    mu, scale, w1, b1, w2, b2, w3, b3 = net

    def silu(t):
        return t / (1 + np.exp(-t.clip(-100.0, 100.0)))

    z = ((x - mu) / scale).clip(-5, 5)
    y = silu(z @ w1.T + b1)
    return (silu(y @ w2.T + b2) @ w3.T + b3)[:, 0]


def margins(x, t, mixed, networks):
    learned = np.mean([forward(x, net) for net in networks], axis=0)
    # Las mixtas más parecidas a llegadas aparecen con frecuencia en la
    # segunda mitad de la ventana. Se eleva el requisito gradualmente.
    confidence = 0.25 * learned - 0.75 * mixed - np.clip(t - 4.5, 0.0, 1.0)
    return learned, confidence


def select(f, g, h, d, previous, current, valid, confidence):
    t = d["t"]
    # No se reabre ningún veto aplicado a una cifra de 636 ni se sustituye
    # un tiempo existente. La fecha procede del mismo reloj que 641S.
    eligible = (
        valid & np.isnan(previous) & np.isnan(current) & np.isfinite(confidence)
        & (t > 0) & (t <= 8) & (h["maxTime"] <= 8) & (h["minTime"] > 0)
        & (h["maxPost"] < 0.12) & (h["maxRest"] < 0.1)
        & (h["maxDef"] < 0.1) & (h["peak"] < 0.15)
        & (abs(t - g["t"]) < 0.25) & (abs(t - h["t"]) < 0.25)
        & (abs(f["t"] - g["t"]) < 0.30)
        & (d["u"] > 0) & (d["c"] > 0) & (d["score"] > 1)
        & (d["mixed"] < -2) & (d["vote"] > 1) & (h["worst"] > 1)
    )
    broad = eligible & (confidence > 4.35)
    strict = broad & (confidence > 4.65) & (h["peak"] < 0.10) & (h["maxRest"] < 0.08)
    return eligible, broad, strict


def from_decisions(a, f, g, h, d, previous, current):
    """Reutiliza la fusión 639 y las lecturas 636 y 641S ya calculadas."""
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        x = design(a, f, g, h, d)
    n = len(x)
    for mask in (a["v"], f["ok"], g["ok"], h["ok"], d["valid"]):
        if np.shape(mask) != (n,) or np.asarray(mask).dtype.kind != "b":
            raise ValueError("Validez incompatible")
    if any(np.shape(v) != (n,) for v in (previous, current, a["clock"])):
        raise ValueError("Decisiones de otras tomas")
    valid = quality(a["clock"], h, d) & a["v"] & f["ok"] & g["ok"]
    valid &= np.isfinite(x).all(axis=1)
    confidence, learned = (np.full(n, np.nan) for _ in range(2))
    idx = np.flatnonzero(valid)
    for start in range(0, len(idx), 512):
        j = idx[start:start + 512]
        learned[j], confidence[j] = margins(x[j], d["t"][j], d["mixed"][j], parameters())
    _, broad, strict = select(f, g, h, d, previous, current, valid, confidence)
    return {
        "confianza": confidence,
        "parejas": learned,
        "estricta": strict,
        "amplia": broad,
        "t": np.where(valid & (d["t"] > 0) & (d["t"] <= 8), d["t"], np.nan),
    }


def scores(a, f, g, h):
    previous = decision636.read(a, f, g, "636")
    d = fusion639.fuse(a, f, g, h)
    current = decision641.combine(previous, a["clock"], f, g, h, d)["641S"]
    return from_decisions(a, f, g, h, d, previous, current)
