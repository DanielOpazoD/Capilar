"""Medir el residuo contra un tejido en reposo sometido a la luz estimada."""

import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos342"
GRID = 0.5 + 0.25 * np.arange(38)


def smooth(x):
    return gaussian_filter1d(x, 0.85, axis=0, mode="nearest")


def light(ref, center, logchange):
    # Cada cuadrante vota según textura, número de testigos y distancia al tejido.
    x, y = center[1:].T
    qx = np.array([12, 36, 12, 36])
    qy = np.array([20, 20, 60, 60])
    dist = ((x[:, None] - qx) / 28) ** 2 + ((y[:, None] - qy) / 47) ** 2
    weight = np.minimum(ref[:, :, 3], 20) / ((1 + dist) * (1 + ref[:, :, 4] ** 2 / 6))
    total = weight.sum(1)
    ext = (ref[:, :, :3] * weight[:, :, None]).sum(1) / np.maximum(
        total[:, None], 0.001
    )
    sd = (abs(ref[:, :, :3] - ext[:, None]) * weight[:, :, None]).sum(
        (1, 2)
    ) / np.maximum(3 * total, 0.001)
    shaft = np.median(logchange[:, 135:], 1)
    scatter = np.median(abs(logchange[:, 135:] - shaft[:, None]), (1, 2))
    shaft = shaft.clip(-25, 25)
    trust = np.minimum(1, total / 8) / (1 + (sd / 3) ** 2)
    ext = ext.clip(-25, 25)
    a = np.column_stack(
        [
            ext,
            shaft,
            trust[:, None] * (ext - shaft),
            ext * np.minimum(1, total[:, None] / 16),
            shaft / (1 + scatter[:, None] / 3),
        ]
    )
    return smooth(a), np.column_stack([trust, sd, scatter, (ref[:, :, 3] > 0).sum(1)])


def observation(raw, ref, center, start):
    z = raw[:, :, :3].astype("f")
    d = 100 * np.log((z[1:] + 0.5) / (z[:1] + 0.5))
    w, q = light(ref, center, d)
    return {
        "rgb": z,
        "reg": raw[1:, :127, 3].astype("f"),
        "w": w,
        "q": q,
        "center": center,
        "start": float(start),
    }


def load(path, digest):
    info = json.loads(path.with_suffix(".json").read_text())
    if info["sha"] != digest:
        raise ValueError("Huella incompatible")
    if "reject" in info:
        return None
    with np.load(path.with_suffix(".npz"), allow_pickle=False) as f:
        if f["sha"].item() != digest:
            raise ValueError("Datos de otra película")
        return observation(f["raw"], f["ref"], f["center"], f["start"].item())


def fit_light(obs, labels):
    # Ajuste robusto a la ganancia logarítmica, sin usar la zona comprimida.
    X = np.concatenate([a["w"] for a in obs])
    Y = np.concatenate(labels)
    gram = np.eye(X.shape[1]) * len(X) * 0.25
    weight = np.ones((len(X), 1))
    for _ in range(5):
        coef = np.linalg.solve(X.T @ (weight * X) + gram, X.T @ (weight * Y))
        err = np.linalg.norm(X @ coef - Y, axis=1)
        weight = 1 / np.maximum(1, err[:, None] / 2)
    return coef


def predicted(a, coef):
    return np.clip(a["w"] @ coef, -20, 20)


def counterfactual(a, gain):
    rest = a["rgb"][:1, :127]
    expected = (rest + 0.5) * np.exp(gain[:, None, :] / 100) - 0.5
    current = a["rgb"][1:, :127]
    # Diferencia de densidad óptica respecto del mismo punto registrado en reposo.
    resid = 100 * np.log((current + 0.5) / (np.clip(expected, 0, 255) + 0.5))
    return expected, resid


def features(a, gain, correct=True):
    if not correct:
        gain = np.zeros_like(gain)
    expected, d = counterfactual(a, gain)
    d = d.clip(-45, 45)
    gr = d[:, :, 1] - d[:, :, 0]
    quality = a["reg"]
    # Primeros 13 puntos históricos y extensión a 127 en el disco.
    from atlas80 import GRID as xy

    radius = np.linalg.norm(xy, axis=1)
    arrays = []
    for use in (radius < 0.80, (radius >= 0.80) & (radius < 1.23), radius >= 1.23):
        c = gr[:, use]
        m = np.median(d[:, use], 1)
        lo, mid, hi = np.percentile(c, [20, 50, 80], axis=1)
        arrays.extend(
            [
                m[:, 0],
                m[:, 1],
                m[:, 2],
                mid,
                lo,
                hi,
                hi - lo,
                m[:, 2] - m[:, 0],
                quality[:, use].mean(1),
            ]
        )
    s = np.median(gr, axis=1)
    score = quality / (quality.mean(1, keepdims=True) + 0.01)
    change = np.linalg.norm(np.diff(a["center"], axis=0), axis=1)
    arrays.extend(
        [
            s,
            np.gradient(smooth(s)),
            (gr * score).sum(1) / (score.sum(1) + 1e-3),
            change,
            (expected >= 250).mean((1, 2)),
            (a["rgb"][1:, :127] >= 250).mean((1, 2)),
        ]
    )
    out = np.column_stack(arrays)
    if not np.isfinite(out).all():
        raise ValueError("Perfil no finito")
    return out.astype("f"), s


def realign(series, delta):
    return np.interp(GRID + delta, GRID, series)
