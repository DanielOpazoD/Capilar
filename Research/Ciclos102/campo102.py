"""Perfiles de 38 ventanas. El lector desconoce las parejas y los colores ideales."""

from pathlib import Path
import numpy as np
from datos import read, write, sha
from evidencia90 import OLD as HIST, CACHE as LAST, samples

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos102"


def path(k):
    if isinstance(k, int) and 96 <= k <= 101:
        return CACHE.parent / "ciclos96" / str(k)
    return (
        LAST
        if k == "simetrico" or k in range(90, 96)
        else HIST
        if isinstance(k, int) and k <= 89
        else CACHE
    ) / str(k)


def supplement(x, prior, rgb):
    value = rgb[..., :3].astype("f")
    rest = value[:, :1]
    delta = value[:, 1:] - rest
    # A spatially constant shift is canceled by the outer references.
    drift = 0.45 * delta[:, :, 13:14] + 0.55 * delta[:, :, 14:]
    relative = (delta[:, :, :13] - drift).reshape(len(x), 38, 39) / 16
    base = (
        np.concatenate([rest[:, :, :13].mean(2), rest[:, :, 13:].mean(2)], 2) / 128.0
        - 1
    )
    obs = np.concatenate(
        [x, prior, relative, np.broadcast_to(base, (len(x), 38, 6))], 2
    )
    assert obs.shape == (len(x), 38, 178) and np.isfinite(obs).all()
    return obs.astype("f")


def profiles(k):
    if k not in ("estres", "deriva") and (isinstance(k, str) or k <= 101):
        import campo96

        return campo96.profiles(k)
    folder = path(k)
    rows = read(folder / "registros.json")
    valid = [r for r in rows if r["idx"] is not None]
    assert all(r["idx"] == i for i, r in enumerate(valid))
    cache = CACHE / "observaciones"
    cache.mkdir(exist_ok=True)
    file = cache / f"{k}.npy"
    if not file.is_file():
        np.save(file, samples(folder, valid))
    x = np.load(file)
    with np.load(folder / "perfiles.npz") as f:
        return rows, supplement(x, f["x"], f["rgb"]), f["v"], f["x"]


def truth(k, rows):
    if k not in ("estres", "deriva") and (isinstance(k, str) or k <= 101):
        import campo96

        return campo96.truth(k, rows)
    with np.load(CACHE / "luz" / f"{k}.npz") as f:
        ix = {v: i for i, v in enumerate(f["keys"])}
        ii = np.array([ix[r["key"]] for r in rows])
        assert len(ix) == len(f["keys"]) and np.all(f["valid"][ii])
        color = (f["rgb"][ii] - f["rest"][ii, None]) / 16
        return f["d"][ii], color.reshape(len(ii), 38, 39)
