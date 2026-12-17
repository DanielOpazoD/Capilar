"""Prueba de visibilidad. Las distancias son fracciones del ancho local D desde la punta."""

import sys

import cv2 as cv
import numpy as np
from scipy.stats import wasserstein_distance

from bandas64 import ROOT, resample, save
from pliegues64 import arms

# Lectura visual exploratoria del mosaico de bandas, en píxeles desde la fila 0 del recorte (0,5 D).
# El primer bloque (30) orientó el diseño de la variante, el segundo se leyó sin ver el detector.
GUIDE = [
    90,
    109,
    92,
    124,
    100,
    124,
    99,
    74,
    101,
    139,
    88,
    108,
    106,
    101,
    99,
    86,
    None,
    93,
    119,
    108,
    101,
    109,
    120,
    120,
    None,
    104,
    97,
    111,
    111,
    None,
]
READ = [
    108,
    91,
    None,
    104,
    102,
    121,
    71,
    113,
    100,
    113,
    84,
    None,
    94,
    111,
    76,
    103,
    135,
    128,
    95,
    99,
    115,
    133,
    130,
    80,
    132,
    111,
    84,
    96,
    103,
    129,
    None,
    127,
    110,
    103,
    118,
    104,
    110,
    104,
    92,
    112,
]
REF = 0.5 + np.array(READ, float) / 96.0
THRESHOLD = 1.8
TOL = 0.12


def find(img, lo=0.84, hi=2.08):
    """Buscador inspirado en Pulp.swift. Coordenadas desde la punta, sin usar los rótulos."""
    D = img.shape[1]
    green = cv.GaussianBlur(img[..., 1].astype("f"), (0, 0), max(0.35, D * 0.015))
    y, s = np.meshgrid(np.arange(lo, hi + 0.001, 0.01), [-0.19, 0.0, 0.19])
    x = np.array([-0.26, -0.13, 0.0, 0.13, 0.26])
    b = y.reshape(-1, 1) + s.reshape(-1, 1) * x + 0.2 * x * x
    mx = np.broadcast_to(((x + 0.5) * D - 0.5).astype("f"), b.shape)

    def sample(k):
        return cv.remap(
            green,
            mx,
            ((b + k) * D - 0.5).astype("f"),
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )

    c = sample(0.0)
    v = 100.0 * (np.minimum(sample(-0.095), sample(0.095)) - c) / np.maximum(30.0, c)
    scores = np.sort(v, axis=1)[:, 1]
    i = scores.argmax()
    return float(y.flat[i]), float(scores[i])


def describe(x):
    if not len(x):
        return None
    return dict(zip(("q1", "median", "q3"), np.quantile(x, [0.25, 0.5, 0.75]).tolist()))


def profile(imgs):
    # Perfil axial con el nivel lento de iluminación sustraído en escala común.
    vals = []
    for i in imgs:
        g = resample(i, 32)[:, 10:22, 1].astype("f").mean(1)
        a = cv.GaussianBlur(g[:, None], (1, 0), sigmaX=0.0, sigmaY=4.0)[:, 0]
        vals.append(100.0 * (a - g) / np.maximum(30, a))
    return np.array(vals)


def detect(imgs, truth=None):
    loc, strength = np.array([find(i) for i in imgs]).T
    yes = strength >= THRESHOLD
    m = dict(
        n=len(imgs), detected=int(yes.sum()), peak=describe(strength), location=describe(loc[yes])
    )
    if truth is not None:
        valid = np.isfinite(truth)
        dist = np.abs(truth - loc)
        m.update(
            nRef=int(valid.sum()),
            near=int((valid & yes & (dist <= TOL)).sum()),
            off=int((valid & yes & (dist > TOL)).sum()),
            unclear=int((~valid & yes).sum()),
            absent=int((valid & ~yes).sum()),
            error=describe(dist[valid & yes]),
        )
    return m


def audit(name):
    photos = np.load(ROOT / "fotos.npz")
    synth = np.load(ROOT / f"{name}-still.npz")
    selected = photos["frames"][30:]
    obs = {}
    for j, arm in enumerate(("fotos", *arms(name))):
        m = synth["mode"] == j - 1
        imgs = selected if j == 0 else synth["patch"][m]
        ref = REF if j == 0 else (None if arm == "liso" else synth["location"][m])
        z = dict(n=len(imgs), width=describe(photos["d"][30:] if j == 0 else synth["d"][m]))
        if ref is not None:
            a = REF[np.isfinite(REF)]
            v = ref[np.isfinite(ref)]
            z.update(landmark=describe(v), distance=float(wasserstein_distance(a, v)))
        for d in (48, 32, 18, 12):
            z[str(d)] = detect([resample(i, d) for i in imgs], ref)
        if j:
            z["reduced"] = detect(synth["low"][m], ref)
        curves = profile(imgs)
        z["average"] = np.mean(curves, axis=0).round(5).tolist()
        if not j:
            real = np.array(z["average"])
        z["profileMAE"] = float(abs(real[31:65] - np.array(z["average"])[31:65]).mean())
        obs[arm] = z
    save(ROOT / f"{name}-bandas.json", obs)
    for k, x in obs.items():
        print(k, x.get("landmark"), x.get("distance"), x["profileMAE"])
        print(
            [
                (
                    d,
                    x[d]["detected"],
                    x[d].get("near"),
                    x[d].get("off"),
                    round(x[d]["peak"]["median"], 2),
                )
                for d in ("48", "32", "18", "12", "reduced")
                if d in x
            ]
        )


if __name__ == "__main__":
    audit(sys.argv[1])
