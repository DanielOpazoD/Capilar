"""Reproducir las entradas RGB de 436 y 436R y seguir la huella del simulador."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import banco436
import banco436r
import cv2 as cv
import numpy as np
from banco51 import transport
from banco323 import g
from factorial362 import Branch

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/ciclos438/tejido439"
BANKS = (banco436, banco436r)


def init():
    cv.setNumThreads(1)


def spatial(h, cam, r, pipe, indices, motion):
    """Remuestreo del atlas sin consultar la respuesta cromática ni el gemelo."""
    sim = g.base
    shape = h.owner.shape
    height, width = shape
    _, rot = sim.paths(r["schedule90"], width, height)
    region = np.stack((h.foot, h.owner == h.target, h.owner >= 0), axis=-1).astype("f")

    def warp(image, mat):
        return cv.warpAffine(
            image, mat, (width, height), borderMode=cv.BORDER_REPLICATE
        )

    result = []
    for i in indices:
        k = i - pipe.start
        z = region.copy()
        if cam.active or r["tilt"] or r["shine62"]:
            src = cam.lookup[k - 1][0]
            z[cam.y, cam.x] = cv.remap(region, src, None, cv.INTER_LINEAR)[:, 0]
        z = warp(z, transport(r, k / 30).astype("f"))
        if r["arm90"] & 2 and k / 30 > r["schedule90"]["cameraStart"]:
            z = warp(z, rot[k])
        if motion:
            x, y = pipe.shift[i] * 1.5
            z = warp(z, np.array([[1, 0, x], [0, 1, y]], "f"))
        foot, target, skin = z.transpose(2, 0, 1)
        mask = np.where(skin >= 0.5, 3, 4)
        mask[target >= 0.5] = 2
        mask[(target >= 0.5) & (foot >= 0.1)] = 1
        mask[(target >= 0.5) & (foot >= 0.5)] = 0
        assert np.any(mask == 0) and np.any(mask == 2)
        result.append(mask.astype("uint8"))
    return np.stack(result)


class Sink:
    """El codificador se reemplaza por un colector de entradas, solo en la regeneración."""

    returncode = 0

    def __init__(self, pipe, key):
        self.pipe = pipe
        self.key = key
        self.stdin = self
        self.samples = []

    def write(self, data):
        if self.key[-1] == 18 and self.pipe.index in self.pipe.indices:
            self.samples.append(
                np.frombuffer(data, np.uint8).reshape(self.pipe.h, self.pipe.w, 3)
            )
        return len(data)


class Recorder(Branch):
    def __enter__(self):
        self.streams = {k: Sink(self, k) for k in self.paths}
        return self


def scene(sim, seed, folder, meta):
    import subprocess

    import banco69
    from banco354 import curve

    conditions = sim.factors(seed)
    tag, goal, limit, amp, arm = sim.design(seed)
    first = sim.GROUPS[tag].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, exposure81=1.0, crf=18)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    indices = n + round(goal * 30) + np.r_[0:15, 30:45]
    assert indices[-1] <= n + 300
    arrays = {"indices": indices}
    for family in ("hill", "doble"):
        for case in ("llega", "detenida"):
            stop = case == "detenida"
            r = dict(
                cfg,
                goal=None if stop else goal,
                virtual=goal,
                tissue81=amp,
                family=family,
                case="parada" if stop else "lento",
                mode="brusca" if stop else "completa",
                soft=0.0,
                ceiling=limit if stop else 0,
            )
            rows = {
                (x["light"], x["motion"], x["crf"]): x
                for x in meta
                if x["family"] == family and x["case"] == case
            }
            assert set(rows) == set(conditions)
            paths = {k: folder / (v["key"] + ".mp4") for k, v in rows.items()}
            r["key"] = paths[conditions[0]].stem
            # El generador lee este archivo para su informe de codificación, que se descarta.
            # Las fuentes se validan con los SHA reales de RGB y de entrada a H.264.
            paths[conditions[0]].touch()
            pipe = Recorder(paths, h.rest.shape, n, seed, pos, tag="examen")
            pipe.rates = [18, 28]
            pipe.indices = set(indices)
            cam = b.sim.Shade(r, h)
            cam.refine = True
            with patch.object(
                banco69,
                "subprocess",
                SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
            ):
                b.paint(h, r, folder, cam, curve)
            assert cam.n == 300
            for k, row in rows.items():
                assert (
                    pipe.raw.hexdigest() == row["raw"]
                    and pipe.feed[k].hexdigest() == row["feed"]
                )
                if k[-1] == 18:
                    color = np.stack(pipe.streams[k].samples)
                    assert len(color) == len(indices)
                    arrays[row["key"]] = color
                    name = "mask" + str(k[1])
                    if name not in arrays:
                        arrays[name] = spatial(h, cam, r, pipe, indices, k[1])
    return arrays


def run(seed):
    sim = next(b for b in BANKS if any(seed in g for g in b.GROUPS.values()))
    path = OUT / f"{seed}.npz"
    data = (sim.ROOT / f"meta/{seed}.json").read_bytes()
    digest = sha256(data + Path(__file__).read_bytes()).hexdigest()
    if path.exists():
        with np.load(path) as z:
            assert z["proof"].item() == digest
        return seed
    sim.renderer()
    with TemporaryDirectory() as folder:
        arrays = scene(sim, seed, Path(folder), json.loads(data))
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez(f, proof=digest, **arrays)
    tmp.replace(path)
    return seed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("seeds", nargs="*", type=int)
    options = parser.parse_args()
    seeds = options.seeds or [
        seed for bank in BANKS for group in bank.GROUPS.values() for seed in group
    ]
    OUT.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(options.workers, initializer=init) as pool:
        for j, k in enumerate(pool.map(run, seeds), 1):
            print(j, k, flush=True)
