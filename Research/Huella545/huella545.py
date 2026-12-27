"""Estimador de la huella sobre las vistas del contacto. No lee el resto de la curva."""

import json
import numpy as np
from grupos544 import WORK as PRIOR
from extraer545 import WORK, SEEDS, NEW
from malla545 import UV, C25, A25, C81, A169
from sensor534 import W, H

FIXED = {"centro": np.array([84]), "C25": C25, "A25": A25, "C81": C81, "A169": A169}


def masks(s):
    path = (WORK if s in NEW else PRIOR) / f"masks/{s}.npz"
    with np.load(path) as f:
        return f["masks"], f["steps"]


def anchor_mask(pair, m):
    stack, steps = pair
    frame = (0.60 + m["onset"] - m["pre"]) * 30
    return stack[np.argmin(abs(steps - frame))]


def locations(m):
    return np.array(m["center"]) * [W, H] + UV * (m["rad"] * W)


def classes(mask, points):
    ix = np.rint((points + 0.5) * (mask.shape[1] / W) - 0.5).astype(int)
    x, y = ix.T
    valid = (x >= 0) & (y >= 0) & (x < mask.shape[1]) & (y < mask.shape[0])
    out = np.full(len(x), 4)
    out[valid] = mask[y[valid], x[valid]]
    return out


def fit():
    from sklearn.ensemble import ExtraTreesRegressor

    rows = []
    labels = []
    for s in SEEDS["spatial"]:
        pair = masks(s)
        with np.load(WORK / f"data/{s}.npz") as z:
            for m, d in zip(json.loads(str(z["meta"])), z["desc"]):
                if abs(m["onset"] - m["pre"]) > 0.3:
                    continue
                c = classes(anchor_mask(pair, m), locations(m))
                rows.append(d)
                labels.append(np.stack([c <= 1, c == 0], 1))
    model = ExtraTreesRegressor(
        n_estimators=64,
        max_depth=12,
        min_samples_leaf=18,
        max_features=0.65,
        n_jobs=4,
        random_state=545,
    ).fit(np.vstack(rows), np.vstack(labels))
    return model


def probabilities(model, desc):
    a = model.predict(desc.reshape(-1, desc.shape[-1])).reshape(*desc.shape[:-1], 2)
    return a.astype("f")


def support(name, probs):
    if name in FIXED:
        w = np.zeros(len(UV), "f")
        w[FIXED[name]] = 1
        return w
    outer, core = probs.T
    return np.where(outer >= 0.60, outer * (0.5 + 0.5 * core), 0)


def raster(mask, pts, r, scale=4):
    # Integración por subpíxeles a resolución común. Cada posición cuenta una sola vez.
    n = scale * W
    h = scale * H
    a = np.zeros((h + 1, n + 1), np.int16)
    x0, y0 = np.ceil((pts + 0.5 - 0.11 * r) * scale - 0.5).astype(int).T
    x1, y1 = np.ceil((pts + 0.5 + 0.11 * r) * scale - 0.5).astype(int).T
    x0, x1 = np.clip([x0, x1], 0, n)
    y0, y1 = np.clip([y0, y1], 0, h)
    for y, x, v in ((y0, x0, 1), (y1, x1, 1), (y0, x1, -1), (y1, x0, -1)):
        np.add.at(a, (y, x), v)
    # La región está limitada a la imagen. Se integra solo su rectángulo contenedor.
    area = a[
        min(y0, default=0) : max(y1, default=0), min(x0, default=0) : max(x1, default=0)
    ]
    yy, xx = np.where(area.cumsum(0).cumsum(1) > 0)
    iy = ((yy + min(y0, default=0) + 0.5) * mask.shape[0] / h).astype(int)
    ix = ((xx + min(x0, default=0) + 0.5) * mask.shape[1] / n).astype(int)
    c = mask[iy, ix]
    denom = h * n / mask.size
    return np.array(
        [
            (c <= 1).sum() / max(1, denom * (mask <= 1).sum()),
            (c == 0).sum() / max(1, denom * (mask == 0).sum()),
            (c <= 1).sum() / max(1, len(c)),
            (c > 2).sum() / max(1, len(c)),
            len(c) / scale**2,
        ]
    )


def audit(mask, m, p):
    r = m["rad"] * W
    xy = locations(m)
    rows = {
        name: raster(mask, xy[support(name, p) > 0], r) for name in [*FIXED, "huella"]
    }
    # El centro geométrico de la zona intensa es un oráculo, solo para esta prueba.
    cy, cx = np.where(mask == 0)
    c = (np.array([cx.mean(), cy.mean()]) + 0.5) * W / mask.shape[1] - 0.5
    for name in ["C25", "A25"]:
        for dx in (0, 0.2, 0.4):
            rows[f"{name}+{dx}"] = np.mean(
                [
                    raster(mask, c + (UV[FIXED[name]] + np.array(d) * dx) * r, r)
                    for d in (
                        [(0, 0)] if dx == 0 else [(1, 0), (-1, 0), (0, 1), (0, -1)]
                    )
                ],
                0,
            )
    return rows


if __name__ == "__main__":
    import joblib

    model = fit()
    joblib.dump(model, WORK / "spatial.local", compress=2)
    print("OK", model.n_features_in_, flush=True)
