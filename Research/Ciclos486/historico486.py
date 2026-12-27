"""Misma ruta para vídeo único y por lotes. Separar la reconstrucción y la lectura."""

import json, sys
import numpy as np
from rutas490 import WORK
from datos483 import sample, fuse
from recentrar481 import realign
import superficie468, oculto482


def signals(a, samples, surface):
    new, d = realign(samples, a)
    orig = oculto482.predict(surface, samples)
    if not d["used"]:
        return d, orig, orig, sample(samples)
    moved = superficie468.estimate(new)
    return d, oculto482.predict(moved, new), orig, sample(new)


def prepare(tag):
    from concurrent.futures import ThreadPoolExecutor
    import cv2

    cv2.setNumThreads(1)
    rows = json.loads((WORK / f"rows{tag}.json").read_text())
    maps = json.loads((WORK / f"superficie490{tag}.json").read_text())
    paths = json.loads((WORK / f"trayectoria490{tag}.json").read_text())
    temporal = np.load(WORK / f"490{tag}.npy")
    patches = np.load(WORK / f"patch490{tag}.npy")

    def one(r):
        a = paths[r["key"]]
        with np.load(WORK / "local486" / (r["key"] + ".npz"), allow_pickle=False) as z:
            assert z["sha"].item() == r["sha"]
            samples = {k: z[k] for k in z.files if k not in ("summary", "sha")}
        d, h, b, p = signals(a, samples or None, maps[r["key"]]["surface"])
        r.update(trajectory=a, recenter=d, occlusion=h, stationary=b)
        return p

    with ThreadPoolExecutor(3) as executor:
        corrected = np.stack(list(executor.map(one, rows)))
    x = np.stack([fuse(t, p) for t, p in zip(temporal, corrected, strict=True)])
    base = np.stack([fuse(t, p) for t, p in zip(temporal, patches, strict=True)])
    np.savez(WORK / f"signals{tag}.npz", x=x, base=base)
    (WORK / f"aligned{tag}.json").write_text(json.dumps(rows, allow_nan=False))
    print("tejido", tag, len(rows), flush=True)


def infer(tag):
    import inferir483, torch

    torch.set_num_threads(1)
    rows = json.loads((WORK / f"aligned{tag}.json").read_text())
    with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as z:
        for key, field in [("x", "boundary"), ("base", "fixed")]:
            for r, p in zip(rows, inferir483.predict(z[key]), strict=True):
                r[field] = p
    (WORK / f"features{tag}.json").write_text(json.dumps(rows, allow_nan=False))
    print("red", tag, len(rows), flush=True)
    return rows


if __name__ == "__main__":
    for tag in sys.argv[2:]:
        {"prepare": prepare, "infer": infer}[sys.argv[1]](tag)
