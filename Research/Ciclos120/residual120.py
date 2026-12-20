"""Experimentos históricos sobre color residual y T90 sin reglas de admisión."""

from bancos120 import FIT, ROOT, folder, oracle, read, write, CACHE
import numpy as np
import time

AXIS = np.arange(38) * 0.25 + 0.5


def history(banks):
    out = []
    for k in banks:
        dest = folder(k)
        while not (dest / "rows.json").exists():
            time.sleep(2)
        rr = read(dest / "rows.json")
        t = np.array([r["T"] or -1 for r in rr if r["idx"] is not None])
        d, y = oracle(k, rr)
        x = np.load(dest / "x.npy")
        old = np.load(dest / "c116.npy")
        out.append((x, y, d, t, old))
    return [np.concatenate(z) for z in zip(*out)]


def crossing(d):
    # Sólo para comparar curvas internas. No usar este primer paso como anuncio.
    mask = d <= 0.10
    j = mask.argmax(1)
    idx = np.arange(len(d))
    high = d[idx, np.maximum(j - 1, 0)]
    low = d[idx, j]
    t = AXIS[j] - 0.25 * np.clip((0.10 - low) / np.maximum(1e-7, high - low), 0, 1)
    return np.where(mask.any(1), np.where(j == 0, 0.5, t), np.nan)


def clockMetrics(d, t):
    z = crossing(d)

    def report(g):
        ok = g & np.isfinite(z)
        error = z[ok] - t[ok]
        return dict(
            n=int(g.sum()),
            crossed=int(ok.sum()),
            hit=int((abs(error) < 0.5).sum()),
            mae=float(np.mean(abs(error))) if error.size else None,
            bias=float(error.mean()) if error.size else None,
        )

    return dict(
        all=report(t > 0),
        slow=report(t >= 6),
        controls=int((t < 0).sum()),
        spuriousCrossings=int((np.isfinite(z) & (t < 0)).sum()),
    )


def identify(color, initial):
    # Proyección por zona sobre el primer vector disponible. No tiene acceso al T90.
    c = color.reshape(len(color), 38, 13, 3)
    p = c[:, :1]
    denom = (p * p).sum(3)
    depth = (c * p).sum(3) / np.maximum(denom, 0.0001)
    scale = initial[:, None, None]
    return dict(
        center=depth[:, :, 0] * scale[:, :, 0],
        median=np.median(depth, 2) * scale[:, :, 0],
        pooled=(c * p).sum((2, 3)) / np.maximum(denom.sum(2), 0.0001) * scale[:, :, 0],
    )


def colorStats(p, y, d):
    err = abs(p - y).reshape(len(y), 38, 13, 3) * 16
    avg = err.mean((2, 3))
    out = dict(
        levels=float(avg.mean()),
        tail=float(avg[:, -4:].mean()),
        boundary=float(avg[abs(d - 0.10) <= 0.03].mean()),
        byZone=err.mean((0, 1, 3)).tolist(),
        byChannel=err.mean((0, 1, 2)).tolist(),
    )
    return out


def test():
    x, y, d, t, old = history(FIT[:6])
    clocks = {"simulatedDeficit": clockMetrics(d, t)}
    for label, a in [("clean", y), ("sensor", x[:, :, 133:172]), ("pred116", old)]:
        for kind, s in [("firstVisible", np.ones(len(t))), ("knownGlobal", d[:, 0])]:
            for pos, curve in identify(a, s).items():
                clocks[label + "_" + kind + "_" + pos] = clockMetrics(curve, t)
    report = dict(
        n=len(t),
        firstDeficitQuantiles=np.quantile(d[t > 0, 0], [0.1, 0.5, 0.9]).tolist(),
        clocks=clocks,
        sensor=colorStats(x[:, :, 133:172], y, d),
        pred116=colorStats(old, y, d),
    )
    write(ROOT / "r120/Contraste.json", report)
    for k in [
        "simulatedDeficit",
        "clean_firstVisible_center",
        "clean_firstVisible_pooled",
        "clean_knownGlobal_pooled",
        "sensor_firstVisible_pooled",
        "pred116_firstVisible_pooled",
    ]:
        print(k, clocks[k]["slow"], clocks[k]["spuriousCrossings"])


if __name__ == "__main__":
    test()
