"""Misma geometría, tiempos y calidad que en RGB sin pérdidas. Sólo cambian píxeles."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json, time
import numpy as np
import atlas80 as atlas
from local142 import registered
from bancos150 import CACHE

folder = CACHE / "codec"
out = folder / "fijo"


def extract(key):
    dest = out / (key + ".npz")
    if dest.is_file():
        return key
    paths = {l: folder / l / (key + ".mp4") for l in ["rgb0", "crf18", "hevc10"]}
    paths["crf27"] = CACHE / "estres/reto/clips" / (key + ".mp4")
    original = atlas.patch
    seg = {}
    coordinates = []

    def keep(x, xy):
        if x.ndim == 3:
            coordinates.append(xy.copy())
        return original(x, xy)

    def windows(p, s):
        seg.update(s)
        return raw_windows(p, s)

    raw_windows = atlas.windows
    with patch.object(atlas, "patch", keep), patch.object(atlas, "windows", windows):
        raw, start = registered(paths["rgb0"])
    data = {}
    with np.load(folder / "rgb0/raw" / (key + ".npz")) as z:
        if raw is None:
            assert not z["x"].size
        else:
            np.testing.assert_array_equal(z["x"], raw)
            assert abs(float(z["start"]) - start) < 1e-6
    if raw is not None:
        assert len(coordinates) == 39
        for k, p in paths.items():
            q = raw.copy()
            for i, (im, xy) in enumerate(
                zip(raw_windows(p, seg), coordinates, strict=True)
            ):
                q[i, :, :3] = original(atlas.cv.GaussianBlur(im, (5, 5), 0.95), xy)[
                    :, ::-1
                ]
            data[k] = q
        np.testing.assert_array_equal(data["rgb0"], raw)
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(tmp, **data)
    tmp.replace(dest)
    return key


if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    todo = set(range(7300001, 7300097))
    with ProcessPoolExecutor(2) as pool:
        while todo:
            jobs = []
            for s in sorted(todo):
                p = folder / f"{s}.json"
                if not p.is_file():
                    continue
                keys = json.loads(p.read_text())["keys"]
                if all((folder / "rgb0/raw" / (k + ".npz")).is_file() for k in keys):
                    todo.remove(s)
                    jobs += keys
            if jobs:
                list(pool.map(extract, jobs))
                print(len(todo), flush=True)
            else:
                time.sleep(4)
