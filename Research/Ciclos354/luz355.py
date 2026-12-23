"""Corrección residual y eje de color aprendidos sobre intervenciones de luz en ajuste."""

import json

import numpy as np
from scipy.ndimage import gaussian_filter1d

from banco354 import HERE

PARAM = HERE / "Luz355.json"


def design(z):
    # Los testigos externos y la falange se observan al mismo tiempo que el pulpejo.
    r = z["ref"]
    ext, shaft = r[:, :, :3], r[:, :, 3:6]
    conf = z["confidence"]
    return np.concatenate(
        [
            r,
            ext * np.minimum(1, conf[:, :, 3:4] / 3),
            (ext - shaft) / (1 + conf[:, :, 2:3]),
            np.gradient(ext, axis=1),
        ],
        2,
    )


def colors(z):
    return np.stack([z["g"], z["b"]], axis=-1)


def fit(z):
    # Cada fila contrasta un video intervenido con su gemelo estable.
    # Variaciones de exposición producidas por el operador afectan también al control.
    ok = z["valid"].reshape(-1, 4)
    mask = ok[:, 0:1] & ok[:, 1:]

    def contrast(u):
        a = u.reshape(-1, 4, 38, u.shape[-1])
        return (a[:, 1:] - a[:, :1])[mask].reshape(-1, u.shape[-1]).astype(float)

    X = contrast(design(z))
    Y = contrast(np.median(colors(z), axis=2))
    good = (abs(Y).max(1) < 18) & (abs(X).max(1) < 40)
    X, Y = X[good], Y[good]
    assert len(Y) > 5000
    weight = np.ones((len(Y), 1))
    for _ in range(7):
        coef = np.linalg.solve(
            X.T @ (X * weight) + 0.16 * len(X) * np.eye(X.shape[1]), X.T @ (Y * weight)
        )
        e = Y - X @ coef
        weight = 1 / np.maximum(1, np.linalg.norm(e, axis=1, keepdims=True) / 1.5)
    # Eje que minimiza la respuesta a la luz, con regularización para no borrar el tejido.
    ratio = float(
        np.clip(
            (e[:, 0] * e[:, 1] * weight[:, 0]).sum()
            / ((e[:, 1] ** 2 * weight[:, 0]).sum() + 0.5 * len(e)),
            0,
            0.95,
        )
    )
    return {
        "coef": coef.tolist(),
        "beta": ratio,
        "comparisons": int(mask.sum()),
        "windows": len(Y),
        "before": np.mean(abs(Y), axis=0).tolist(),
        "after": np.mean(abs(e), axis=0).tolist(),
    }


def settings():
    return json.loads(PARAM.read_text())


def adjusted(z, cfg, perturbation=0):
    d = design(z) @ np.asarray(cfg["coef"], dtype="f")
    # Sensibilidad a un error de ganancia suave que crece durante el video.
    ramp = 1 - np.exp(-(np.arange(38) * 0.25 + 0.5) / 1.8)
    residual = perturbation * ramp[:, None] * np.array([1.0, 1.3])
    return colors(z) - (d.clip(-7, 7) + residual)[:, :, None, :]


def smooth(s):
    return gaussian_filter1d(s, 0.95, axis=1, mode="nearest")


def representation(z, cfg, perturbation=0, freeze=False):
    y = adjusted(z, cfg, perturbation)
    if freeze:
        # Intervención en los canales de color antes de calcular diferencias o resúmenes.
        y[:, 26:] = y[:, 25:26]
    g, b = np.moveaxis(y, -1, 0)
    s = 0.74 * g + 0.26 * b
    first = np.maximum(np.percentile(s[:, :4], 75, axis=1, keepdims=True), 0)
    a = 0.75 * first + 0.25 * np.median(first, axis=2, keepdims=True)
    scale = np.hypot(a, 2.5 * np.maximum(0.6, z["noise"][:, None, None]))
    shape = smooth(np.clip(s / scale, -1.3, 2.3))
    # Forma y magnitud permanecen disponibles en canales diferentes.
    center = np.median(shape, 2)
    den = np.median(scale, 2)
    raw = smooth(np.median(s, 2))
    ortho = smooth(np.median(g - cfg["beta"] * b, 2))
    rate = -np.gradient(center, axis=1) / 0.25
    rel = rate / np.maximum(0.17, center)
    q10, q90 = np.percentile(shape, [10, 90], axis=2)
    outer = shape[:, :, 5:].mean(2)
    inner = shape[:, :, :5].mean(2)
    derivative = np.gradient(shape, axis=1)
    trend = shape[:, :-4] - shape[:, 4:]
    coherent = np.mean(trend > 0, axis=2)

    def lag(u, k=4):
        return u[:, np.maximum(np.arange(38) - k, 0)] - u

    extras = [
        center,
        raw / 25,
        inner,
        outer,
        inner - outer,
        q10,
        q90,
        q90 - q10,
        rate,
        rel.clip(-2, 2),
        np.gradient(rate, axis=1),
        lag(center),
        lag(center, 8),
        lag(raw) / 25,
        ortho / den,
        ortho / 25,
        lag(ortho) / 25,
        smooth(np.median(g, 2)) / 25,
        smooth(np.median(b, 2)) / 25,
        np.median(abs(derivative), 2),
        np.pad(coherent, ((0, 0), (4, 0)), constant_values=0.5),
        np.broadcast_to(den / 25, center.shape),
        np.gradient(smooth(outer - inner), axis=1),
    ]
    return np.concatenate([shape, np.stack(extras, axis=2)], axis=2).astype("f")


if __name__ == "__main__":
    from collections import Counter

    from preparar355 import read

    rr, z = read("ajuste")
    counts = Counter(r["sha"] for r in rr)
    z["valid"] &= np.array([counts[r["sha"]] == 1 for r in rr])
    cfg = fit(z)
    PARAM.write_text(json.dumps(cfg, indent=2) + "\n")
    print(cfg["comparisons"], cfg["before"], cfg["after"], cfg["beta"])
