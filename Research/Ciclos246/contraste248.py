"""Cambios de ln(G/R) respecto de reposo y falange. Indicadores de sensibilidad."""

from color247 import GROUPS
from rutas246 import T, LAST
import numpy as np


def contrast(raw):
    a = np.asarray(raw, dtype="f")
    r, g = a[..., 0], a[..., 1]
    support = (r > 2) & (r < 253) & (g > 2) & (g < 253)
    x = np.log(g.clip(1) / r.clip(1))
    w = (support[:, 1:] & support[:, :1]) * (
        0.10 + np.minimum(a[:, 1:, :, 3], a[:, :1, :, 3]).clip(0, 1)
    )
    weight = w @ GROUPS.T
    delta = ((x[:, 1:] - x[:, :1]) * w) @ GROUPS.T / weight.clip(0.0001)
    # Los tres niveles de falange se separan del halo. No se divide el ruido por sqrt(n).
    refs = delta[:, :, 6:]
    shaft = np.median(refs, 2)
    y = delta[:, :, 4] - shaft
    sectors = delta[:, :, :4] - shaft[:, :, None]
    area = np.median(np.abs(sectors - y[:, :, None]), axis=2)
    drift = np.median(np.abs(refs - shaft[:, :, None]), axis=2)
    early = y[:, :2].mean(1)
    late = y[:, -4:].mean(1)
    late_area = area[:, -4:].mean(1)
    vary = np.hypot(y[:, -4:].std(1), np.hypot(late_area, drift[:, -4:].mean(1)))
    pre = np.hypot(np.median(area, axis=1), np.median(drift, axis=1))
    bleach = np.hypot(y[:, :2].std(1), area[:, :2].mean(1))
    noise = np.sqrt(vary**2 + 0.81 * pre**2 + 0.01 * bleach**2 + 0.003**2)
    margin = 0.1 * early - late
    spatial = weight[:, :, :4] > 0.04
    complete = spatial.all(2) & ((weight[:, :, 6:] > 0.04).sum(2) >= 2)
    valid = complete[:, :2].any(1) & (complete[:, -4:].sum(1) >= 3) & (early > 0.01)
    score = np.where(valid, margin / noise, 0)
    return np.column_stack(
        [
            early,
            late,
            margin,
            noise,
            valid,
            score,
            early / noise,
            pre,
            drift[:, -4:].mean(1),
            late_area,
            complete.mean(1),
            complete[:, -4:].mean(1),
            (sectors[:, -4:].mean(1) < 0.1 * early[:, None]).sum(1),
            y[:, -8:-4].mean(1) - late,
            delta[:, -4:, 5].mean(1) - shaft[:, -4:].mean(1),
        ]
    )


def summary(raw):
    z = np.concatenate([contrast(raw[i : i + 64]) for i in range(0, len(raw), 64)])
    assert np.isfinite(z).all()
    return z


def save(k):
    folder = T / "contraste"
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / (k + ".npy")).exists():
        return
    raw = np.load(LAST / "reticula" / (k + ".npy"), mmap_mode="r")
    np.save(folder / (k + ".npy"), summary(raw))
    print(k, len(raw), flush=True)


if __name__ == "__main__":
    save("dev")
    for p in sorted((LAST / "reticula").glob("*.npy")):
        save(p.stem)
