"""Geometría de referencia del pulpejo en las manos simuladas del banco 466."""

import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import banco69
import cv2 as cv
import numpy as np
from banco323 import g
from banco354 import curve
from rastreo459 import INNER, SIZE, SLOTS, TIMES
from regenerar439 import Recorder
from verdad459 import transport459

import banco466

OUT = Path(__file__).resolve().parents[2] / "build/ciclos462/verdad"


def scene(seed, folder):
    root = banco466.ROOT
    rows = json.loads((root / f"meta/{seed}.json").read_text())[:3]
    assert [r["crf"] for r in rows] == [0, 18, 28] and all(
        r["case"] == "llega" for r in rows
    )
    row = rows[0]
    meta = json.loads((root / "fotos" / (row["key"] + ".json")).read_text())
    assert meta["sha"] == row["sha"]
    if "reject" in meta:
        return dict(reject=meta["reject"], sha=row["sha"], maxerr=0.0)
    src = np.load(root / "fotos" / (row["key"] + ".npz"))
    assert src["sha"].item() == row["sha"]
    xy = (src["center"] + 0.5) * np.array([3.0, 3.2], "f") - 0.5
    start = float(src["start"])
    cfg0 = banco466.design(seed)
    first = banco466.GROUPS[cfg0["tag"]].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=cfg0["arm"], exposure81=1.0, crf=18)
    r = dict(
        cfg,
        goal=cfg0["goal"],
        virtual=cfg0["goal"],
        tissue81=cfg0["contrast"],
        family=cfg0["family"],
        case="lento",
        mode="completa",
        soft=0.0,
        ceiling=0.0,
        key=rows[1]["key"],
        neighbor=cfg0["neighbor"],
    )
    n = round(r["start"] * 30)
    ht, w = h.rest.shape[:2]
    scale = np.array(SIZE, dtype="f") / [w, ht]
    # Regeneración RGB por el mismo reloj decodificado de la toma.
    indices = np.ceil((start + TIMES - 0.015) * 30).astype(int)
    assert min(indices - n) > 0 and max(indices - n) <= 300
    atlas = b.sim.material(h, cfg)[0]
    key = row["light"], row["motion"], 18
    paths = {key: folder / (r["key"] + ".mp4")}
    paths[key].touch()
    pipe = Recorder(paths, h.rest.shape, n, seed, atlas[0], tag="examen")
    pipe.rates = [18]
    pipe.indices = set(np.r_[0:11, indices])
    cam = b.sim.Shade(r, h)
    cam.refine = True
    with patch.object(
        banco69, "subprocess", SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn)
    ):
        b.paint(h, r, folder, cam, curve)
    assert cam.n == 300
    assert (
        pipe.raw.hexdigest() == row["raw"] and pipe.feed[key].hexdigest() == row["feed"]
    )
    assert row["feed"] == row["decodedRGB"]
    samples = pipe.streams[key].samples
    raw = np.stack(
        [cv.resize(f[:, :, 0], SIZE, interpolation=cv.INTER_AREA) for f in samples]
    )
    rest = np.rint(np.mean(raw[:11], 0)).astype("u1")
    _, rot = b.paths(r["schedule90"], w, ht)
    points = (xy[0] + INNER + 0.5) / scale - 0.5
    actual = np.vstack((points, atlas))
    truth = []
    maxerr = 0.0
    for i in indices:
        v, err = transport459(
            actual.astype("f"), int(i - n), r, cam, pipe, row["motion"], rot
        )
        truth.append((v + 0.5) * scale - 0.5)
        maxerr = max(maxerr, err)
    return dict(
        trajectory=np.array(truth),
        center=xy[0],
        centers=xy[SLOTS],
        atlas=(atlas + 0.5) * scale - 0.5,
        rest=rest,
        frames=raw[11:],
        motion=row["motion"],
        arm=cfg0["arm"],
        level=row["light"],
        maxerr=maxerr,
        offset=start - n / 30,
        sha=row["sha"],
        native=[w, ht],
    )


def one(seed):
    if os.getenv("CONTINUAR462") == "1" and (OUT / f"{seed}.npz").exists():
        with np.load(OUT / f"{seed}.npz", allow_pickle=False) as z:
            row = json.loads((banco466.ROOT / f"meta/{seed}.json").read_text())[0]
            assert z["sha"].item() == row["sha"]
            return seed, round(float(z["maxerr"]), 4)
    with TemporaryDirectory(dir=OUT) as tmp:
        info = scene(seed, Path(tmp))
    np.savez_compressed(OUT / f"{seed}.npz", **info)
    return seed, round(info["maxerr"], 4)


if __name__ == "__main__":
    assert __debug__
    OUT.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(
        int(os.getenv("CAP_TRUTH", "2")), initializer=banco466.renderer
    ) as pool:
        for tag in sys.argv[1:]:
            for seed, err in pool.map(one, banco466.GROUPS[tag]):
                print(seed, err, flush=True)
