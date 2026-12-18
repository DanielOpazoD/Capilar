"""Muestreo emparejado en las posiciones inferidas por 67, sin acceso a la geometría del generador."""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np
import torch
from evidencias67 import sample
from inferir67 import fingerprint, load, run
from registro67 import register
from relevo67 import read
from trayectoria67 import clock, onset

from banco68 import HERE, ROOT, SETS, save, sha


def colors(x, xy):
    # 13 centros, 8 en el anillo exterior, 15 en la falange y cuatro medias de escena.
    center = xy[:, :1]
    halo = center + 1.65 * (xy[:, 5:] - center)
    proximal = 0.5 * (xy[:, 7:8] - xy[:, 11:12])
    across = 0.5 * (xy[:, 5:6] - xy[:, 9:10])
    shifts = np.array([(u, v) for u in (2.25, 2.9, 3.55) for v in (-1.05, -0.54, 0.0, 0.54, 1.05)])
    shaft = center + proximal * shifts[None, :, 0:1] + across * shifts[None, :, 1:2]
    points = np.concatenate((xy, halo, shaft), 1)
    rgb = sample(x, points)[..., ::-1]
    quadrants = x.reshape(len(x), 2, 40, 2, 24, 3).mean((2, 4)).reshape(len(x), 4, 3)[..., ::-1]
    return np.concatenate((rgb, quadrants), 1).astype("f")


def observe(x, z, q, t, xy=None):
    start, k = onset(q, z, t)
    if xy is None:
        xy = register(x, z, q, t)[0]
    pos = xy.copy()
    found = start is not None
    early = t < start - 2.15 if found else np.zeros(len(t), bool)
    j = int(np.searchsorted(t, start + 0.5)) if found else len(x)
    usable = bool(early.sum() >= 3 and j + 1 < len(x) and k is not None)
    if usable:
        pos[early] = np.median(z[:, j : j + 2, :, 5:7], axis=(0, 1))
    pix = colors(x, pos)
    rest = np.median(pix[early], axis=0) if usable else np.zeros((40, 3), "f")
    return dict(
        pix=pix, rest=rest, start=start if found else -1.0, ok=usable, visible=z[..., 2].mean(0), xy=xy
    )


def single(job):
    folder, seed, fps = job
    cv.setNumThreads(1)
    with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
        a = f["rgb"]
    with np.load(ROOT / "red" / f"{seed}.npz", allow_pickle=False) as f:
        seq = [observe(x, z, q, clock(len(x), fps)) for x, z, q in zip(a, f["z"], f["q"], strict=True)]
    np.savez(ROOT / "puntos" / f"{seed}.npz", **{k: np.stack([r[k] for r in seq]) for k in seq[0]})


def prepare(name, nets, pool):
    stamp = time.monotonic()
    folder = ROOT / name
    jobs = []
    for i, seed in enumerate(SETS[name]):
        inp = folder / f"{seed}.json"
        for _ in range(1500):
            if inp.exists() and inp.stat().st_size > 8:
                break
            time.sleep(1.0)
        if not inp.exists():
            raise TimeoutError(inp)
        dest = ROOT / "red" / f"{seed}.npz"
        if not dest.exists():
            with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
                a = f["rgb"]
            z, q = run(nets, a)
            np.savez(dest, z=z, q=q)
        if not (ROOT / "puntos" / dest.name).exists():
            jobs.append(pool.submit(single, (folder, seed, read(inp)[0]["fps"])))
        if len(jobs) > 24:
            jobs.pop(0).result()
        if (i + 1) % 64 == 0:
            print(name, i + 1, round(time.monotonic() - stamp, 1), flush=True)
    for job in jobs:
        job.result()
    save(
        ROOT / "puntos" / (name + ".json"),
        dict(tracker=fingerprint(), code=sha(HERE / "muestras68.py"), count=len(SETS[name])),
    )
    print(name, "listo", round(time.monotonic() - stamp, 2), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(2)
    for path in ["red", "puntos"]:
        (ROOT / path).mkdir(exist_ok=True)
    models = [load(i) for i in range(3)]
    with ProcessPoolExecutor(int(os.getenv("NPROC", "4"))) as pool:
        for k in sys.argv[1:]:
            prepare(k, models, pool)
