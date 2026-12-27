"""Ensayo reversible de ancla transversal en la falange. Desplazamiento axial, sin producir T90."""

import cv2 as cv
import numpy as np

from anatomia64 import THRESHOLD, describe, find
from bandas64 import ROOT, resample, save
from pliegues64 import arms


def track(ref, tgt, mark, include=True):
    """Traslación local por votación de parches. Nunca toma la punta tapada como plantilla."""
    D = ref.shape[1]
    assert tgt.shape == ref.shape
    a, b = [im[..., 1].astype("f") for im in (ref, tgt)]
    h = max(2, round(D * 0.113))
    k = max(3, round(D * 0.135))
    maxxy = max(3, round(0.155 * D))
    votes = []
    for j, y in enumerate(np.array([0, 0.24, 0.48, 0.72]) + mark):
        if not j and not include:
            continue
        u = round(y * D - 0.5)
        if u + h + maxxy >= len(a) or u - h - maxxy < 0:
            continue
        for i, x in enumerate([0.30, 0.50, 0.70]):
            v = round(x * D - 0.5)
            left = max(0, v - k - maxxy)
            temp = a[u - h : u + h + 1, v - k : v + k + 1]
            if temp.std() < 1.1:
                continue
            roi = b[u - h - maxxy : u + h + maxxy + 1, left : v + k + maxxy + 1]
            q = cv.matchTemplate(roi, temp, cv.TM_CCOEFF_NORMED)
            _, strength, _, (vx, vy) = cv.minMaxLoc(q)
            if strength < 0.67 or vx in (0, q.shape[1] - 1) or vy in (0, q.shape[0] - 1):
                continue

            def refine(x, y, z):
                return np.clip(0.5 * (z - x) / max(1.0e-6, 2 * y - x - z), -0.5, 0.5)

            dx = (vx + left - v + k + refine(*q[vy, vx - 1 : vx + 2])) / D
            dy = (vy - maxxy + refine(*q[vy - 1 : vy + 2, vx])) / D
            votes.append((dx, dy, strength, j, i))
    if len(votes) < 3:
        return
    u = np.array(votes)
    dist = np.linalg.norm(u[:, None, :2] - u[None, :, :2], axis=-1)
    groups = dist <= 0.055
    best = groups[(groups @ (u[:, 2] ** 3)).argmax()]
    valid = u[best]
    if len(valid) < 3 or min(len(set(valid[:, i])) for i in [3, 4]) < 2:
        return
    return float(np.median(valid[:, 1]))


def challenge(img, seed, j):
    # Un mismo par de imágenes tiene dos hipótesis de movimiento bajo la oclusión.
    rng = np.random.default_rng([64087, seed, j])
    D = img.shape[1]
    y, x = np.indices(img.shape[:2], dtype="f")
    vx = rng.uniform(-0.06, 0.06)
    vy = rng.uniform(-0.115, 0.115)
    angle = rng.uniform(-0.06, 0.06)
    dy = vy + angle * (x / D - 0.5)
    dx = vx - angle * (y / D - 1.5)
    target = cv.remap(img, x - D * dx, y - D * dy, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
    # Variación de exposición, brillo móvil, ruido y sombra del contacto.
    z = target.astype("f") * rng.uniform(0.93, 1.07) + rng.normal(0, 1.4, target.shape)
    if j % 2:
        d2 = (x / D - rng.uniform(0.25, 0.75)) ** 2 + (y / D - rng.uniform(1.25, 1.90)) ** 2
        z += (rng.uniform(20.0, 65.0) * np.exp(-d2 / 0.02))[..., None]
    edge = rng.uniform(0.84, 1.14) + rng.uniform(-0.13, 0.13) * (x / D - 0.5)
    z[y / D < edge] = rng.uniform(60.0, 180.0)
    z -= (np.exp(-(((y / D - edge) / 0.037) ** 2)) * 39.0)[..., None]
    # Traslación de un punto material en x=0,5 D que se proyecta de nuevo en el eje.
    return np.clip(z, 0, 255).astype("u1"), float(vy), float(rng.choice([-1.0, 1.0]) * 0.08)


def summary(e):
    active = [r for r in e if r is not None]
    return dict(
        trials=len(e),
        tracked=len(active),
        near=sum(x < 0.05 for x in active),
        wrong=sum(x >= 0.05 for x in active),
        error=describe(active),
    )


def study(name):
    synth = np.load(ROOT / f"{name}-still.npz")
    pts = np.load(ROOT / "fotos.npz")["frames"][30:]
    result = {}
    for k, arm in enumerate(("fotos", *arms(name))):
        f = pts if k == 0 else synth["patch"][synth["mode"] == k - 1]
        seeds = np.arange(40) if k == 0 else synth["seed"][synth["mode"] == k - 1]
        measures = {k: [] for k in ("quieto", "campo", "soloTextura", "pliegue", "oculto")}
        for im, seed in zip(f, seeds):
            a = resample(im, 32)
            pos, score = find(a)
            for j in range(10):
                b, dy, extra = challenge(a, seed, j)
                r = track(a, b, 1.55)
                t = track(a, b, pos, False) if score >= THRESHOLD else None
                u = track(a, b, pos) if score >= THRESHOLD else None
                for tag, val, truth in [
                    ("quieto", 0, dy),
                    ("campo", r, dy),
                    ("soloTextura", t, dy),
                    ("pliegue", u, dy),
                    ("oculto", u, dy + extra),
                ]:
                    measures[tag].append(abs(val - truth) if val is not None else None)
        result[arm] = {k: summary(v) for k, v in measures.items()}
        print(arm, [(k, w["near"], w["wrong"]) for k, w in result[arm].items()])
    save(ROOT / f"{name}-rastreo.json", result)


if __name__ == "__main__":
    import sys

    study(sys.argv[1])
