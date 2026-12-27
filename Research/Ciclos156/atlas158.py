"""Segundo registro de parches. Regularizar el desplazamiento local sin mezclar colores."""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json, time
import numpy as np
import atlas80 as atlas
from local142 import registered

CACHE = Path(__file__).resolve().parents[2] / "build/ciclos156"
D = CACHE / "registro"
grid = atlas.GRID
d2 = np.sum((grid[None] - grid[:, None]) ** 2, axis=2)
kernel = np.exp(-d2 / 0.40) * (d2 > 0.0001) * (d2 < 1.0)
kernel /= kernel.sum(1, keepdims=True)


def regularize(xy, q, prior):
    # Sólo los 127 puntos interiores pueden prestarse información. Las 23
    # referencias externas y la geometría inicial permanecen sin cambios.
    delta = xy[:127] - prior[:127]
    quality = q[:127, None]
    rel = kernel * quality.T
    initial = (rel @ delta) / np.maximum(rel.sum(1, keepdims=True), 0.001)
    robust = quality / (
        1 + (np.linalg.norm(initial - delta, axis=1, keepdims=True) / 0.40) ** 2
    )
    support = kernel @ robust
    consensus = (kernel @ (robust * delta)) / np.maximum(support, 0.001)
    step = (consensus - delta) * np.clip(3.0 * support, 0, 0.85) * (1 - 0.5 * quality)
    result = xy.copy()
    result[:127] += step / np.maximum(
        1, np.linalg.norm(step, axis=1, keepdims=True) / 0.55
    )
    return result


def run(path):
    xy = []
    windows = []
    original = atlas.register
    extract = atlas.windows

    def save(p, seg):
        v = extract(p, seg)
        windows.extend(v)
        return v

    def local(first, frame, base, prior, strength):
        y, q, err = original(first, frame, base, prior, strength)
        xy.append((y, regularize(y, q, prior)))
        return y, q, err

    with patch.object(atlas, "register", local), patch.object(atlas, "windows", save):
        raw, start = registered(path)
    if raw is None:
        return {}
    y = raw.copy()
    for i, (im, coords) in enumerate(zip(windows[1:], xy, strict=True), 1):
        y[i, :, :3] = atlas.patch(atlas.cv.GaussianBlur(im, (5, 5), 0.95), coords[1])[
            :, ::-1
        ]
    np.testing.assert_array_equal(y[:, 127:], raw[:, 127:])
    return dict(start=start, x=raw, stable=y, coords=np.array(xy, dtype="f"))


def work(job):
    label, key = job
    dest = D / f"{key}_{label}.npz"
    if dest.exists():
        return
    src = CACHE / "estres" if label == "crf27" else CACHE / "codec/rgb0"
    p = src / "reto/clips" if label == "crf27" else src
    data = run(p / (key + ".mp4"))
    with np.load(src / "raw" / (key + ".npz")) as f:
        if data:
            np.testing.assert_array_equal(data["x"], f["x"])
            assert abs(float(f["start"]) - data["start"]) < 1e-6
        else:
            assert not f["x"].size
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(tmp, **data)
    tmp.replace(dest)


if __name__ == "__main__":
    D.mkdir(exist_ok=True)
    todo = set(range(7700001, 7700097))
    with ProcessPoolExecutor(3) as pool:
        while todo:
            jobs = []
            for seed in sorted(todo):
                p = CACHE / f"codec/{seed}.json"
                if not p.exists():
                    continue
                keys = json.loads(p.read_text())["keys"]
                if not all(
                    (CACHE / f"codec/rgb0/raw/{k}.npz").exists()
                    and (CACHE / f"estres/raw/{k}.npz").exists()
                    for k in keys
                ):
                    continue
                todo.remove(seed)
                jobs += [(l, k) for k in keys for l in ("crf27", "rgb0")]
            if jobs:
                list(pool.map(work, jobs))
                print(len(todo), flush=True)
            else:
                time.sleep(4)
