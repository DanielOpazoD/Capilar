"""T90 pasivo. La comparación virtual recibe exclusivamente su propio brazo."""

import json
import sys

import numpy as np

from banco590 import HERE, WORK
from espectro592 import physical

RULE = HERE / "Criterio593.json"


def direction(x):
    # Distancia entre inicio y cola en el plano perpendicular a la dirección
    # del cambio inicial, descontando su covariación observada.
    w = np.stack(
        [x[:, :, 7], x[:, :, 7] - x[:, :, 8], x[:, :, 10] - x[:, :, 9] / 3], 2
    ).astype(float)
    f = -w[:, :40, 0] / np.maximum(0.2, -w[:, :4, 0].mean(1, keepdims=True))
    v = (f[:, :, None] * w[:, :40]).sum(1)
    v /= np.maximum(1e-7, np.linalg.norm(v, axis=1, keepdims=True))
    r = w - (w * v[:, None]).sum(2, keepdims=True) * v[:, None]
    change = r[:, 75:].mean(1) - r[:, :40].mean(1)
    c = r - r.mean(1, keepdims=True)
    cov = c.transpose(0, 2, 1) @ c / 101 + np.eye(3) * 1e-6
    return np.sqrt(
        np.maximum(
            0, (change * np.linalg.solve(cov, change[:, :, None])[:, :, 0]).sum(1)
        )
    )


def candidate(x, p, q=None):
    if q is None:
        q = physical(x)
    drift = direction(x)
    # Solo redes con acceso a la cámara. No entran los canales de polarización.
    clocks = p[:, 1:3].reshape(len(x), 8, 13)
    prob = 0.5 * (clocks[:, :, 0] + clocks[:, :, 10])
    net = np.median(clocks[:, :, 8], 1)
    sd = np.std(clocks[:, :, 8], 1)
    s = prob.mean(1) - 0.35 * prob.std(1)
    rgb = q["rgb_d"]
    red = q["d"]
    fit = 0.5 * (red + rgb)
    t = 0.56 * net + 0.44 * fit
    spread = np.maximum.reduce(
        [sd, q["s"], q["rgb_s"], abs(red - rgb) * 0.5, abs(net - fit) * 0.5]
    )
    ensemble = ((p[:, :3, :, 0] + p[:, :3, :, 10]) * 0.5).mean((1, 2))
    score = ensemble + 0.70 * q["support"] - 0.08 * drift - 0.36 * spread
    signal = (q["a"] > 0.20) & (q["G"] > 0) & (q["snr"] > 6)
    confirm = (q["m"] > 1.2) & (q["rgb_m"] > 1.2) & (q["l"] < 0.1) & (q["rgb_l"] < 0.1)
    timed = (net > 0) & (net < 8) & (fit > 0) & (fit < 8) & (spread < 0.28)
    good = signal & confirm & timed & np.isfinite(score)
    return {
        "time": t,
        "score": score,
        "net": net,
        "fit": fit,
        "signal": signal,
        "confirm": confirm,
        "timed": timed,
        "good": good,
        "spread": spread,
        "drift": drift,
        "prob": s,
        "forest": q["support"],
    }


def decisions(c, base, cut):
    accept = c["good"] & (c["score"] > cut)
    # El filtro de revisión solo puede quitar una cifra aceptada por la base.
    # La corrección temporal usa dos estimaciones y limita desplazamientos.
    trusted = c["signal"] & (c["drift"] < 2.0) & (c["prob"] > 0.12)
    agree = abs(base - c["net"]) < 0.40
    revised = np.where(agree, 0.70 * base + 0.30 * c["net"], base)
    review = np.where(trusted, revised, np.nan)
    return {
        "base": base,
        "revision": review,
        "expansion": np.where(accept, c["time"], np.nan),
        "union": np.where(
            np.isfinite(review), review, np.where(accept, c["time"], np.nan)
        ),
    }


def read(name):
    with np.load(WORK / f"{name}_x.npz") as f:
        x = f["optica"]
    with np.load(WORK / f"{name}_fisica.npz") as f:
        q = dict(f)
    p = np.load(WORK / f"{name}_redes.npy", allow_pickle=False)
    return x, p, q


def rows(name):
    key = "cuadros" if name in ("parcial", "menos1", "menos3") else name
    return json.loads((WORK / f"{key}_y.json").read_text())


def reference(name):
    key = "cuadros" if name in ("parcial", "menos1", "menos3") else name
    path = WORK / f"{key}_metal.npz"
    if not path.exists():
        path = WORK / f"{key}_base.npz"
    with np.load(path) as f:
        return f["c582"]


def calibrate():
    samples = []
    for key in ["desarrollo", "calibra"]:
        x, p, q = read(key)
        c = candidate(x, p, q)
        y = np.array([row["verdad"] or 0.0 for row in rows(key)])
        failed = (y == 0) | (abs(c["time"] - y) >= 0.5)
        samples.append(c["score"][c["good"] & failed])
    # Encima del mayor error admisible observado en ajuste. Sin promesa
    # de seguridad en otra distribución. No se usan bancos de examen.
    cut = float(np.ceil(1000 * max(np.max(a) for a in samples)) / 1000 + 0.040)
    RULE.write_text(
        json.dumps({"corte": cut, "ajuste": ["desarrollo", "calibra"]}, indent=2) + "\n"
    )


def evaluate(name):
    x, p, q = read(name)
    c = candidate(x, p, q)
    cut = json.loads(RULE.read_text())["corte"]
    out = decisions(c, reference(name), cut)
    for j, k in enumerate(["centro", "espectro", "geometria", "virtual"]):
        if j == 3 and name not in (
            "desarrollo",
            "calibra",
            "nuevo",
            "adverso",
            "replica",
        ):
            continue
        a = p[:, j]
        t = np.median(a[:, :, 8], 1)
        support = (a[:, :, 0] + a[:, :, 10]).mean(1) / 2
        out[k] = np.where(
            (support > 0.5) & (t > 0) & (t <= 8) & (x[:, :, :20] != 0).any((1, 2)),
            t,
            np.nan,
        )
    np.savez(WORK / f"{name}_decision.npz", **out)
    np.savez(WORK / f"{name}_detalle.npz", **c)
    print(name, len(x), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "ajustar":
            calibrate()
        else:
            evaluate(name)
