"""Referencias disjuntas y celdas fijas del atlas del pulpejo."""

from pathlib import Path
import numpy as np
from datos import read, write, sha
from evidencia90 import spatial
from atlas80 import GRID
import campo102 as prior

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos120"


def history(k):
    return k == "simetrico" or isinstance(k, int) and k <= 107


def path(k):
    return prior.path(k) if history(k) else CACHE / str(k)


def truth(k, rr):
    if history(k):
        return prior.truth(k, rr)
    with np.load(CACHE / "luz" / f"{k}.npz") as f:
        ix = {v: i for i, v in enumerate(f["keys"])}
        ii = np.array([ix[r["key"]] for r in rr])
        assert len(ix) == len(f["keys"]) and np.all(f["valid"][ii])
        return f["d"][ii], ((f["rgb"][ii] - f["rest"][ii, None]) / 16).reshape(
            len(ii), 38, 39
        )


zone = ((GRID[:, None] - GRID[None, :13]) ** 2).sum(2).argmin(1)
M = np.eye(13, dtype="f")[zone]
M /= M.sum(0)


def extra(raw):
    value = raw.astype("f")
    rgb = value[..., :3] / 255
    lin = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    density = np.log(lin + 0.012)
    delta = (density[:, 1:] - density[:, :1]) * 4
    quality = value[:, 1:, :, 3:4]
    parts = []
    for block in (slice(127, 135), slice(135, 150)):
        signal = delta[:, :, block]
        loc = np.median(signal, 2)
        mad = np.median(abs(signal - loc[:, :, None]), 2)
        parts.extend([loc, mad, quality[:, :, block].mean(2)])
    tissue = np.concatenate([delta[:, :, :127], quality[:, :, :127]], 3)
    pooled = np.einsum("btic,ij->btjc", tissue, M, optimize=True)
    return (
        np.concatenate([*parts, pooled.reshape(len(raw), 38, 52)], 2)
        .clip(-8, 8)
        .astype("f")
    )


def augment(first, raw):
    return np.concatenate([first, extra(raw)], axis=2)


def profiles(k):
    base = path(k)
    rr = read(base / "registros.json")
    rows = [r for r in rr if r["idx"] is not None]
    assert all(r["idx"] == i for i, r in enumerate(rows))
    cache = CACHE / "observaciones"
    cache.mkdir(exist_ok=True)
    dest = cache / f"{k}.npy"
    if not dest.exists():
        values = []
        for i in range(0, len(rows), 32):
            block = []
            for r in rows[i : i + 32]:
                with np.load(base / "raw" / (r["key"] + ".npz")) as f:
                    block.append(f["x"])
            raw = np.stack(block)
            values.append(np.concatenate([spatial(raw), extra(raw)], 2))
        tmp = dest.with_suffix(".partial.npy")
        np.save(tmp, np.concatenate(values))
        tmp.replace(dest)
    x = np.load(dest)
    with np.load(base / "perfiles.npz") as f:
        old = f["x"]
        a = prior.supplement(x[:, :, :96], old, f["rgb"])
        data = np.concatenate([a, x[:, :, 96:]], 2)
        assert data.shape == (len(rows), 38, 244) and np.isfinite(data).all()
        return rr, data, f["v"], old
