"""Aviso experimental por parche. Sin incidencia sobre la autorización del T90."""

from pathlib import Path
import json
import numpy as np
import cv2 as cv

HERE = Path(__file__).resolve().parent


def features(rgb):
    x = rgb.astype(float)
    means = x.mean(-2)
    std = x.std(-2)
    r = x[..., 0]
    cols = [
        means[..., 0],
        means[..., 1],
        means[..., 2],
        r.min(-1),
        r.max(-1),
        *np.moveaxis(std, -1, 0),
        (r >= 250).mean(-1),
        (r >= 254).mean(-1),
        (r >= 246).mean(-1),
        std[..., 0] / (std[..., 1] + 0.4),
    ]
    for i in (1, 2):
        cov = (
            (r - r.mean(-1, keepdims=True)) * (x[..., i] - means[..., i, None])
        ).mean(-1)
        cols.append(cov / (std[..., 0] * std[..., i] + 0.4))
    return np.stack(cols, -1)


def estimate(pixels, cfg):
    z = (features(pixels) - cfg["base"]) / cfg["scale"]
    return 1 / (1 + np.exp(-np.clip(z @ cfg["coef"] + cfg["intercept"], -40, 40)))


def assess():
    from camara79 import SEEDS, HOME, jobs
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score

    data = []
    for _, m, _ in jobs():
        with np.load(HOME / m["key"] / "datos.npz") as d:
            mask = d["fluxClip"]
            if not mask.size:
                continue
            for arm in ("codec", "calida", "rodilla"):
                x = d["pix_" + arm]
                y = (
                    mask[..., 0].sum(-1) >= 5
                    if arm == "calida"
                    else np.zeros(x.shape[:2], bool)
                )
                data.append((m["seed"], arm, x, y))
    train = [r for r in data if r[0] in SEEDS[:8]]
    test = [r for r in data if r[0] in SEEDS[8:]]
    assert not set(r[0] for r in train) & set(r[0] for r in test)
    X = features(np.stack([a[2] for a in train])).reshape(-1, 14)
    y = np.stack([a[3] for a in train]).ravel()
    mu = X.mean(0)
    sd = X.std(0).clip(0.01)
    model = LogisticRegression(max_iter=500).fit((X - mu) / sd, y)
    cfg = dict(
        base=mu.tolist(),
        scale=sd.tolist(),
        coef=model.coef_[0].tolist(),
        intercept=float(model.intercept_[0]),
    )
    (HERE / "Parche.json").write_text(json.dumps(cfg, indent=1))
    result = dict(
        trainHands=len(set(r[0] for r in train)), testHands=len(set(r[0] for r in test))
    )
    for label in ("todas", "codec", "calida", "rodilla"):
        part = [r for r in test if label == "todas" or label == r[1]]
        x = np.stack([a[2] for a in part])
        true = np.stack([a[3] for a in part])
        red = (x[..., 0] >= 250).mean(-1)
        prob = estimate(x, cfg)

        def measure(a):
            return dict(
                hits=int(((a >= 0.5) & true).sum()),
                false=int(((a >= 0.5) & ~true).sum()),
                missed=int(((a < 0.5) & true).sum()),
                brier=float(((a - true) ** 2).mean()),
                auc=float(roc_auc_score(true.ravel(), a.ravel()))
                if true.any() and not true.all()
                else None,
            )

        result[label] = dict(
            n=int(true.size),
            positive=int(true.sum()),
            base=measure(red),
            model=measure(prob),
        )
    (HERE / "Detalle.json").write_text(json.dumps(result, indent=1))
    print(result["todas"])


def check(path, row):
    # Usar las marcas de tiempo de la película, sin suponer 30 fps.
    if row.get("seg") is None or row.get("points") is None:
        return None
    from camara79 import patches, GRID

    xy = row["points"]["xy"][14:]
    if len(xy) != len(GRID):
        return None
    cap = cv.VideoCapture(str(path))
    pixels = []
    try:
        while len(pixels) < len(GRID):
            ok, f = cap.read()
            if not ok:
                return None
            timestamp = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            k = len(pixels)
            if timestamp + 1e-6 < row["seg"]["start"] + GRID[k]:
                continue
            if timestamp - row["seg"]["start"] - GRID[k] > 0.1:
                return None
            pixels.append(patches(f, xy[k]))
    finally:
        cap.release()
    cfg = json.loads((HERE / "Parche.json").read_text())
    prob = estimate(np.array(pixels), cfg)
    # Las regiones no son independientes. Contar ventanas, no pacientes.
    return dict(
        zonas=13,
        ventanas=38,
        fraccionAlerta=float((prob >= 0.5).mean()),
        porZona=(prob >= 0.5).mean(0).tolist(),
    )


if __name__ == "__main__":
    assess()
