"""Control independiente del movimiento del tejido en el desarrollo de 454."""

import json
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

import cv2 as cv
import numpy as np
import banco454
import banco69
from banco51 import transport
from banco323 import g
from banco354 import curve
from regenerar439 import Recorder
from rastreo459 import INNER, TIMES, SLOTS, SIZE, norm

OUT = Path(__file__).resolve().parents[2] / "build/ciclos456/track"


def transport459(xy, k, r, cam, pipe, motion, rot):
    # Inversión del campo del render de 65 según registro de material de 67.
    assert k > 0 and not r["tilt"] and not r["shine62"]
    u = xy.astype("f").copy()
    if cam.active:
        delta = np.zeros((pipe.h, pipe.w, 2), "f")
        delta[cam.y, cam.x] = cam.lookup[k - 1][0][:, 0] - cam.orig

        def get(p):
            return cv.remap(delta, p[:, None, :], None, cv.INTER_LINEAR)[:, 0]

        for _ in range(8):
            u = xy - get(u)
        err = float(norm(u + get(u) - xy).max())
        assert err < 0.2, err
    else:
        err = 0.0
    a = transport(r, k / 30).astype("f")
    u = u @ a[:, :2].T + a[:, 2]
    if r["arm90"] & 2 and k / 30 > r["schedule90"]["cameraStart"]:
        u = u @ rot[k, :, :2].T + rot[k, :, 2]
    if motion:
        u = u + 1.5 * pipe.shift[k + pipe.start]
    return u, err


def scene(seed, folder):
    root = banco454.ROOT
    assert seed in banco454.GROUPS["desarrollo"]
    rows = json.loads((root / f"meta/{seed}.json").read_text())[:3]
    assert [r["crf"] for r in rows] == [0, 18, 28] and all(
        r["case"] == "llega" for r in rows
    )
    row = rows[0]
    src = np.load(root / "fotos" / (row["key"] + ".npz"))
    assert src["sha"].item() == row["sha"]
    xy = (src["center"] + 0.5) * np.array([3.0, 3.2], "f") - 0.5
    start = float(src["start"])
    cfg0 = banco454.design(seed)
    g.SEEDS = range(31016001, 31016097)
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


if __name__ == "__main__":
    assert __debug__
    cv.setNumThreads(1)
    banco454.renderer()
    OUT.mkdir(exist_ok=True, parents=True)
    for seed in banco454.GROUPS["desarrollo"]:
        with TemporaryDirectory(dir=OUT) as tmp:
            info = scene(seed, Path(tmp))
        np.savez_compressed(OUT / f"{seed}.npz", **info)
        print(seed, round(info["maxerr"], 4), flush=True)
