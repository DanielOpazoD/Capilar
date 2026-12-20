"""Intervención posterior al cruce. Selección exploratoria de positivos emitidos."""

import numpy as np
import torch, cv2 as cv, csv, json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from banco74 import series
from banco72 import fields
from banco68 import Shade
from banco69 import paint
from inferir79 import HERE, HOME, sha
from lector79 import Lector79


@lru_cache
def engine():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return Lector79()


def check(r):
    key = r["key"]
    path = HOME.parent / "r78" / r["group"] / r["name"]
    meta = next(
        a
        for a in json.loads((path / (r["seed"] + ".json")).read_text())
        if a["key"] == key
    )
    out = {
        "key": key,
        "T": meta["T"],
        "recorded": float(r["79_seconds"]),
        "new": not bool(r["77C_seconds"]),
        "variants": {},
    }
    for v in [1.0, 0.0, 0.5]:
        cfg, h, _, _ = list(series(r["name"], int(r["seed"])))[2]
        assert cfg["key"] == key and cfg["mode"] == "rebote"
        h.baseMaps = {}
        fixed = dict(cfg, flare=cfg["flare"] * v)
        t = np.arange(-1, 301) / 30
        a = fields(h, cfg, t)[3]
        b = fields(h, fixed, t)[3]
        assert np.array_equal(a[t <= meta["T"]], b[t <= meta["T"]])
        if v != 1:
            assert (b > a).any()
        folder = HOME / "rebote" / str(v)
        folder.mkdir(exist_ok=True, parents=True)
        camera = Shade(fixed, h)
        camera.refine = True
        result = paint(h, fixed, folder, camera, fields)
        clip = folder / (key + ".mp4")
        assert sha(clip) == result["sha256"]
        if v == 1:
            assert result["sha256"] == meta["sha"]
        row = engine().analizar(clip)
        event = row["event"]
        out["variants"][str(v)] = dict(
            sha=result["sha256"], status=row["reason79"], t=event and event["t90"]
        )
    return out


if __name__ == "__main__":
    rows = [
        r
        for f in ("Comparacion", "Replica")
        for r in csv.DictReader((HERE / (f + ".csv")).open())
        if float(r["T"] or 0) >= 6 and r["79_seconds"] and r["mode"] == "rebote"
    ]
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(check, rows))
    (HERE / "Rebote.json").write_text(json.dumps(results, indent=1))
    for a in results:
        print(
            a["new"],
            a["T"],
            a["recorded"],
            [(b["t"], b["status"]) for b in a["variants"].values()],
        )
