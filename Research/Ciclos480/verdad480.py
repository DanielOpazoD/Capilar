"""Geometría independiente del centro y la zona comprimida en los bancos 478 y 484."""

import json
import subprocess
import time
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

import cv2 as cv
import numpy as np
import sys
import os
from concurrent.futures import ProcessPoolExecutor

if len(sys.argv) > 1 and sys.argv[1] == "478":
    from extension478 import banco478 as bank
else:
    from repeticion484 import banco484 as bank
import banco69
from banco323 import g
from banco354 import curve
from regenerar439 import Recorder
from rastreo459 import INNER, TIMES, SLOTS, SIZE

GEOMETRY = os.getenv("CAP_GEOMETRIA") == "1"
OUT = (
    Path(__file__).resolve().parents[2]
    / "build/ciclos480"
    / ("propiedad481" if GEOMETRY else "verdad480")
)


from verdad459 import transport459


def scene(seed, folder):
    root = bank.ROOT

    rows = json.loads((root / f"meta/{seed}.json").read_text())[:3]
    assert [r["crf"] for r in rows] == [0, 18, 28] and all(
        r["case"] == "llega" for r in rows
    )
    row = rows[0]
    # La geometría también se evalúa cuando la cámara no obtiene un origen.
    photo = root / "fotos" / (row["key"] + ".json")
    deadline = time.monotonic() + 900
    while not GEOMETRY and not photo.is_file():
        if time.monotonic() > deadline:
            raise TimeoutError(photo)
        time.sleep(1.0)
    rejected = GEOMETRY or "reject" in json.loads(photo.read_text())
    if rejected:
        start = float(row["start"])
    else:
        with np.load(photo.with_suffix(".npz")) as src:
            assert src["sha"].item() == row["sha"]
            xy = (src["center"] + 0.5) * np.array([3.0, 3.2], "f") - 0.5
            start = float(src["start"])
    if not -0.45 < start - row["start"] < 0.2:
        rejected = True
        start = float(row["start"])
    cfg0 = bank.design(seed)
    first = bank.GROUPS[cfg0["tag"]].start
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
    ids = h.layers[h.target][0]
    _, _, wgt, _, _ = curve(h, r, np.arange(-n, 301) / 30)
    yy, xx = np.divmod(ids, w)
    restXY = (np.stack((xx, yy), axis=1) + 0.5) * scale - 0.5
    zone = np.zeros(SIZE[::-1])
    xy0 = np.rint(restXY).astype(int)
    np.add.at(
        zone, (xy0[:, 1].clip(0, SIZE[1] - 1), xy0[:, 0].clip(0, SIZE[0] - 1)), wgt
    )
    assert abs(zone.sum() - 1) < 1.0e-6
    # Regeneración RGB por el mismo reloj decodificado de la toma.
    indices = np.ceil((start + TIMES - 0.015) * 30).astype(int)
    assert min(indices - n) > 0 and max(indices - n) <= 300
    atlas = b.sim.material(h, cfg)[0]
    if GEOMETRY:
        # Dato independiente de la medición del color. El operador ocluye un
        # conjunto de rayos, sin especificar presión por unidad de superficie.
        owner = h.owner.copy()
        assert owner.shape == (ht, w) and h.target != h.other
        index = h.operator(0.0)[0]
        mask = np.zeros_like(owner, dtype="u1")
        mask.flat[index] = 1
        return dict(
            atlas=(atlas + 0.5) * scale - 0.5,
            owner=owner,
            mask=mask,
            target=h.target,
            neighbor=h.other,
            withdrawal=int(np.sign(h.side)),
            maxerr=0.0,
            sha=row["sha"],
        )
    if rejected:
        xy = np.repeat(((atlas[0] + 0.5) * scale - 0.5)[None], 39, axis=0)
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
        nominal=rejected,
        zone=zone,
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
    dst = OUT / f"{seed}.npz"
    if dst.exists():
        with np.load(dst) as z:
            if "atlas" in z:
                return seed, "guardado"
    with TemporaryDirectory(dir=OUT) as tmp:
        info = scene(seed, Path(tmp))
    part = dst.with_suffix(".partial.npz")
    np.savez_compressed(part, **info)
    part.replace(dst)
    return seed, round(info["maxerr"], 4)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(
        int(os.getenv("CAP_VERDAD", "1")), initializer=bank.renderer
    ) as pool:
        for tag in sys.argv[2:]:
            for seed, err in pool.map(one, bank.GROUPS[tag]):
                print(seed, err, flush=True)
