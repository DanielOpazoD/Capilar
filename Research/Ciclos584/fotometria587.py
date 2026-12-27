"""Recuperar conjuntamente tiempo y magnitud de las respuestas independientes."""

import sys

import numpy as np

from ajuste586 import _profile, fit
from banco584 import WORK


def gauges(light, bright):
    q = fit(light)
    n = len(light)
    if bright.shape != (n, 101, 4):
        raise ValueError("Faltan las dos respuestas de intensidad y sus testigos")
    quality = (light[:, :, 9:] == 1).all(1)
    rgb = np.isfinite(light[:, :, ::3]).all((1, 2)) & quality[:, 0]
    one = rgb & np.isfinite(light[:, :, 1::3]).all((1, 2)) & quality[:, 1]
    valid = (
        one
        & np.isfinite(light).all((1, 2))
        & quality[:, 2]
        & np.isfinite(bright).all((1, 2))
        & (light[:, :, 6:9] >= 0).all((1, 2))
    )
    safe = np.where(valid[:, None, None], light, 0.0).astype(float)
    b = np.nan_to_num(bright).astype(float)
    # Comprobar si ambas fuentes se comportan igual al medir magnitud y color por separado.
    y = safe[:, :, 1:3]
    amp = np.stack([q["amp1"], q["amp2"]], 1)
    avg = y.mean(2)
    noise = np.sqrt((safe[:, 0, 7:9] ** 2).sum(1)) / 2
    d, h, m, r, s, margin, tail = _profile(avg, noise)
    f = 10 ** (-((np.arange(101)[None, :] * 0.1 / d[:, None]) ** h[:, None]))

    def regress(v):
        return (v * f[:, :, None]).sum(1) / (f**2).sum(1)[:, None]

    denom = np.maximum(0.005, amp)
    density = regress(b[:, :, :2]) / denom
    outer = regress(b[:, :, 2:]) / denom
    # La variación común en el anillo puede simular un efecto central opuesto.
    local = density + outer
    rel = y / denom[:, None, :]
    residual = rel[:, :, 0] - rel[:, :, 1]
    parts = residual[:, 1:].reshape(n, 10, 10).mean(2)
    scale = amp / np.maximum(0.005, q["amp0"][:, None])
    # Fecha por interpolación del déficit medio con contraste sostenido.
    norm = avg / np.maximum(0.005, m)[:, None]
    from ajuste586 import _cross

    cross = _cross(norm)
    end = norm[:, -15:].reshape(n, 3, 5).mean(2)

    def high(a):
        return a.max(1)

    def low(a):
        return a.min(1)

    q.update(
        valid=valid,
        rgb_ok=rgb,
        one_ok=one,
        dual=d,
        disAB=abs(q["t1"] - q["t2"]),
        pairSigma=s,
        expo=h,
        activeMargin=margin,
        tailAB=tail,
        tissue=m,
        relError=r,
        independent=np.minimum(q["margin1"], q["margin2"]),
        last=high(end),
        crossAB=cross,
        ratioAB=low(amp) / np.maximum(0.005, high(amp)),
        centerRatio=low(scale),
        maxRatio=high(scale),
        relativeBrightness=low(density),
        peakBrightness=high(density),
        outer=high(abs(outer)),
        source=low(local),
        agreement=high(abs(parts)),
        sigAB=m / np.maximum(0.00005, noise),
        opticalRatio=high(abs(density - density.mean(1, keepdims=True))),
        lateral=high(np.abs(safe[:, :, 4:6]).mean(1)) / np.maximum(0.005, m),
    )
    return q


if __name__ == "__main__":
    for name in sys.argv[1:]:
        with np.load(WORK / f"{name}_x.npz") as f:
            x, b = f["luz"], f["brillo"]
        v = [gauges(x[i : i + 256], b[i : i + 256]) for i in range(0, len(x), 256)]
        np.savez(
            WORK / f"{name}_fis.npz",
            **{k: np.concatenate([a[k] for a in v]) for k in v[0]},
        )
        print(name, len(x), flush=True)
