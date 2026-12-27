"""Leer detalles locales de las 127 muestras de pulpejo y dos referencias."""

from pathlib import Path
import numpy as np
from atlas80 import GRID
from datos174 import BUILD, read, write

ROOT = Path(__file__).resolve().parent
CACHE = BUILD / "ciclos180"
ZONE = ((GRID[:, None] - GRID[None, :13]) ** 2).sum(-1).argmin(1)
M = np.eye(13, dtype="f")[ZONE]
M /= M.sum(0)


def pool(x):
    return (x.swapaxes(2, 3) @ M).swapaxes(2, 3)


def detail(raw):
    a = raw.astype("f")
    rgb = a[..., :3] / 255
    lin = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    light = np.log(0.012 + lin)
    v = 4 * (light[:, 1:] - light[:, :1])
    q = a[:, 1:, :, 3:]
    refs = []
    for block in [slice(127, 135), slice(135, 150)]:
        z = v[:, :, block]
        loc = np.median(z, 2)
        refs.extend(
            [loc, np.median(abs(z - loc[:, :, None]), 2), q[:, :, block].mean(2)]
        )
    skin = v[:, :, :127]
    quality = q[:, :, :127]
    mean = pool(skin)
    residual = skin - mean[:, :, ZONE]
    chroma = residual[:, :, :, 1:2] - residual[:, :, :, :1]
    # Además de las medias previas, dispersión, asimetría, textura y contraste local.
    lum = residual.mean(-1, keepdims=True)
    coords = (GRID - M.T[ZONE] @ GRID).astype("f")
    extra = pool(
        np.concatenate(
            [
                abs(residual),
                abs(chroma),
                lum * chroma,
                chroma * coords[None, None],
                residual[:, :, :, 1:2] * quality,
                np.maximum(lum - 0.05, 0),
            ],
            -1,
        )
    )
    node = np.concatenate([mean, pool(quality), extra], -1)
    # Cambios en el agregado y en los bordes, independientes del orden de los puntos.
    glob = np.concatenate(
        [
            skin.std(2),
            abs(residual).mean(2),
            np.mean(abs(np.diff(skin, axis=1, prepend=skin[:, :1])), 2),
        ],
        -1,
    )
    out = np.concatenate([node.reshape(len(a), 38, -1), *refs, glob], 2).astype("f")
    assert out.shape == (len(a), 38, 192) and np.isfinite(out).all()
    return out


def folders(k):
    home = CACHE / "banco" if k == 185 else BUILD / f"ciclos{k - 5}"
    return [home / j for j in (str(k) if k != 185 else "173", "deriva", "estres")]


def batch(k):
    if k == 185:
        from sello184 import verify

        verify()
    dest = CACHE / f"celdas{k}.npz"
    if dest.is_file():
        return
    ids = []
    seeds = []
    labels = []
    arr = []
    for folder in folders(k):
        rr = read(folder / "registros.json")
        active = [r for r in rr if r["idx"] is not None]
        assert all(r["idx"] == i for i, r in enumerate(active))
        for i in range(0, len(active), 36):
            raw = []
            for r in active[i : i + 36]:
                with np.load(folder / "raw" / (r["key"] + ".npz")) as f:
                    raw.append(f["x"])
                ids.append(r["key"])
                seeds.append(r["seed"])
                labels.append(
                    [int(r["T"] is not None), r["T"] or -1, r["start"] - r["onset"]]
                )
            arr.append(detail(np.stack(raw)))
    np.savez(
        dest, x=np.concatenate(arr), y=np.asarray(labels, "f"), keys=ids, seed=seeds
    )
    print(k, len(ids), flush=True)


def build():
    z = {}
    groups = {}
    seen = set()
    for tag, ids in [("entrena", [125, 131, 137]), ("verifica", [143])]:
        aa = []
        bb = []
        for k in ids:
            with np.load(CACHE / f"celdas{k}.npz") as f:
                hands = set(f["seed"].tolist())
                assert not seen & hands
                seen.update(hands)
                aa.append(f["x"])
                bb.append(f["y"])
                groups[k] = dict(
                    hands=len(hands),
                    profiles=len(f["x"]),
                    crossing=int(f["y"][:, 0].sum()),
                )
        z[tag + "_x"] = np.concatenate(aa)
        z[tag + "_label"] = np.concatenate(bb)
    write(ROOT / "Banco183.json", groups)
    np.savez(CACHE / "banco183.npz", **z)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as pool:
        list(pool.map(batch, [125, 131, 137, 143]))
        build()
        list(pool.map(batch, [149, 155, 161, 167]))
