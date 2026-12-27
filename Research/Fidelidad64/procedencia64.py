"""¿Se puede adivinar la fuente solo por la estructura de la piel en un recorte interior?"""

import sys

import cv2 as cv
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from bandas64 import ROOT, resample, save
from pliegues64 import arms


def features(img, area, soft):
    D = 24
    g = resample(img, D)[..., 1].astype("f")
    if soft:
        g = cv.GaussianBlur(g, (5, 5), 0.8)
    # Evitar el fondo, el extremo y los bordes. Quitar nivel medio y gradiente plano.
    a, b = (10, 23) if area == "pulpejo" else (28, 47)
    patch = g[a:b, 6:18].astype(float)
    y, x = np.indices(patch.shape)
    z = np.stack((x, y, np.ones_like(x)), axis=2).reshape(-1, 3)
    v = patch.flatten()
    s = (v - z @ np.linalg.lstsq(z, v, rcond=None)[0]).reshape(patch.shape) / max(30.0, v.mean())
    dx = np.diff(s, axis=1)
    dy = np.diff(s, axis=0)
    return np.log(
        np.array(
            [
                s.std(),
                dx.std(),
                dy.std(),
                np.diff(dx, axis=1).std(),
                np.diff(dy, axis=0).std(),
                s.mean(1).std(),
                s.mean(0).std(),
            ]
        )
        + 1.0e-4
    )


def probe(pics, synth, zone, soft):
    real = np.stack([features(im, zone, soft) for im in pics])
    sim = np.stack([features(im, zone, soft) for im in synth])
    assert len(real) == 70 and len(sim) >= 60
    X = np.vstack((real[:30], sim[:-40]))
    Y = np.r_[np.ones(30), np.zeros(len(sim) - 40)]
    estimator = make_pipeline(
        StandardScaler(), LogisticRegression(alpha=1 / 0.3, class_weight="balanced")
    )
    estimator.fit(X, Y)
    p = estimator.decision_function(np.vstack((real[30:], sim[-40:])))
    y = np.repeat([1, 0], 40)
    return dict(
        train=len(Y),
        test=len(p),
        correct=int(((p > 0) == y).sum()),
        auc=float(roc_auc_score(y, p)),
        real=int((p[:40] > 0).sum()),
        synthetic=int((p[40:] <= 0).sum()),
    )


def audit(name):
    imgs = np.load(ROOT / "fotos.npz")["frames"]
    synth = np.load(ROOT / f"{name}-still.npz")
    ans = {}
    for j, k in enumerate(arms(name)):
        m = synth["mode"] == j
        assert len(set(synth["seed"][m])) == m.sum()
        ans[k] = {}
        for area in ("pulpejo", "pliegue"):
            ans[k][area] = [probe(imgs, synth["patch"][m], area, s) for s in (False, True)]
            print(k, area, [(a["correct"], round(a["auc"], 3)) for a in ans[k][area]])
    save(ROOT / f"{name}-origen.json", ans)


if __name__ == "__main__":
    audit(sys.argv[1])
