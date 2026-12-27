"""Testigo óptico con asignación fija al tejido. Solo descriptores observables."""

import numpy as np
from atlas181 import CACHE, ZONE, pool, folders
from datos174 import read


def clean(raw):
    # Desviación cromática y cambios rápidos respecto de vecinos dentro de cada zona.
    # Peso fijo calculado sobre el registro retrospectivo. Se evita cambiar de piel entre cuadros.
    from campo168 import extra

    a = raw.astype("f")
    rgb = a[:, :, :127, :3] / 255
    lin = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    log = np.log(0.012 + lin)
    v = 4 * (log[:, 1:] - log[:, :1])
    dev = v - pool(v)[:, :, ZONE]
    chrom = dev[..., 1] - dev[..., 0]
    jump = np.mean(np.abs(np.diff(dev, axis=1)), axis=(1, 3))
    noise = np.median(abs(chrom), 1)
    sat = (rgb.max((1, 3)) > 0.96) | (rgb.min((1, 3)) < 0.04)
    quality = a[:, 1:, :127, 3].mean(1)
    w = (
        (0.35 + 0.65 * quality.clip(0, 1))
        * (1 - 0.87 * sat)
        / (1 + (noise / 0.16) ** 2 + (jump / 0.22) ** 2)
    )
    w = np.maximum(0.02, w[:, None, :, None]).astype("f")
    robust = pool(v * w) / pool(w)
    x = np.zeros((len(a), 38, 244), "f")
    x[:, :, 178:] = extra(raw)
    x[:, :, 192:].reshape(len(a), 38, 13, 4)[..., :3] = robust.clip(-8, 8)
    return x


def build(k):
    if k == 185:
        from sello184 import verify

        verify()
    import torch
    from inferencia174 import neural
    from fisica176 import infer

    torch.set_num_threads(1)
    keep = []
    keys = []
    for folder in folders(k):
        rr = [r for r in read(folder / "registros.json") if r["idx"] is not None]
        for i in range(0, len(rr), 48):
            raw = []
            for r in rr[i : i + 48]:
                with np.load(folder / "raw" / (r["key"] + ".npz")) as f:
                    raw.append(f["x"])
                keys.append(r["key"])
            keep.append(clean(np.stack(raw)))
    x = np.concatenate(keep)
    d = neural(x)
    np.savez(
        CACHE / f"robusto{k}.npz", keys=keys, red=d["n"][:, -1], fisica=infer(x)[:, -1]
    )
    print(k, len(x), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(build, [149, 155, 161, 167]))
