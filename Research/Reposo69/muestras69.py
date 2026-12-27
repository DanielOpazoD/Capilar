"""Canal por lotes. La inferencia por película y su control usan exactamente las mismas funciones."""

import json
import os
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np
import torch
from banco68 import ROOT as OLD
from capas66 import save, sha
from inferir67 import load, run
from inferir68 import load as decoder
from inferir68 import run as reconstruct

from banco69 import HERE, ROOT, SETS
from reposo69 import GRID, decode, points, segment

HISTORY = ("examen", "camara", "desafio", "otra", "otra_camara", "otro_giro")


def groups(name):
    if name.startswith("h-"):
        subset = name[2:]
        assert subset in HISTORY
        return OLD / subset, sorted(
            set(r["seed"] for r in json.loads((OLD / (subset + ".json")).read_text()))
        )
    return ROOT / name, SETS[name]


def first(arg):
    folder, seed = arg
    p = folder / f"{seed}.json"
    for _ in range(1300):
        if p.is_file() and p.stat().st_size > 50:
            break
        time.sleep(1)
    parts = []
    y = []
    prev = None
    for r in json.loads(p.read_text()):
        path = folder / "clips" / (r["key"] + ".mp4")
        assert sha(path) == r["sha"]
        t, x = decode(path)
        if r.get("fork") is not None and folder.parent == ROOT:
            assert np.array_equal(prev[: r["fork"]], x[: r["fork"]])
        prev = x
        seg = segment(t, x)
        if isinstance(seg, str):
            parts.append(seg)
            y.append(np.zeros((len(GRID), 80, 48, 3), "u1"))
        else:
            parts.append((t, seg))
            np.save(ROOT / "temp" / (r["key"] + ".npy"), x, allow_pickle=False)
            y.append(x[seg["ids"]])
    return parts, np.stack(y)


def inputs(p):
    return p["pix"], p["rest"], p["vis"]


def finish(job):
    folder, seed, parts, zz, qq, tests = job
    rows = json.loads((folder / f"{seed}.json").read_text())
    data = []
    infos = []
    for r, s, z, q in zip(rows, parts, zz, qq, strict=True):
        record = dict(key=r["key"])
        path = ROOT / "temp" / (r["key"] + ".npy")
        if not isinstance(s, str):
            t, seg = s
            x = np.load(path, allow_pickle=False, mmap_mode="r")
            record.update({k: v for k, v in seg.items() if k != "ids"})
            u = seg["start"]
            contact = r.get("pre", r["start"] - 2.06)
            old = np.arange(0, min(16.0, u - 2.15), 0.25)
            early = t[t <= seg["before"]]
            record.update(
                legacy=int(len(old)),
                badLegacy=int((old > contact + 1.0e-6).sum()),
                bad=int((early > contact + 1.0e-6).sum()),
            )
        for test in tests:
            if isinstance(s, str):
                p = s
            else:
                args = dict(old=test == "viejo", hz=int(test) if test.isnumeric() else 30)
                if test == "toque":
                    # Análisis de sensibilidad únicamente, el punto perfecto con error fijo de un píxel.
                    args["touch"] = np.array(r["xy"][0]) + [0.8, -0.6]
                p = points(t, x, seg, z, q, **args)
            record[test] = "ok" if isinstance(p, dict) else p
            if isinstance(p, dict):
                data.append(inputs(p))
                if test == "nuevo":
                    record.update(
                        stable=p["stable"],
                        support=p["support"],
                        delta=p["delta"],
                        origin=p["origin"].tolist(),
                    )
            else:
                data.append(
                    (np.zeros((52, 40, 3), "f"), np.zeros((40, 3), "f"), np.zeros((38, 13), "f"))
                )
        if not isinstance(s, str):
            del x
            path.unlink()
        infos.append(record)
    return infos, [np.stack(v) for v in zip(*data, strict=True)]


def pack(pix, rest, vis, nets):
    est = reconstruct(nets, pix, rest)
    clean = np.concatenate(
        (
            est["delta"].mean(1),
            est["d"].mean(1)[..., None],
            est["noise"].mean(1)[..., None],
            est["d"].std(1)[..., None],
        ),
        -1,
    )
    return dict(rgb=pix[:, 14:], ref=rest, clean=clean[:, 14:], vis=vis)


def init():
    cv.setNumThreads(1)
    torch.set_num_threads(1)


def main():
    init()
    trackers = [load(i) for i in range(3)]
    optics = decoder()
    (ROOT / "temp").mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "7")), initializer=init) as pool:
        for name in sys.argv[1:]:
            tic = time.monotonic()
            folder, ids = groups(name)
            out = ROOT / "puntos" / name
            out.mkdir(exist_ok=True, parents=True)
            tests = (
                ["nuevo"]
                if name in ("entrena", "verifica") or name.startswith("h-")
                else ["nuevo", "viejo", "4", "15", "toque"]
            )
            todo = [i for i in ids if not (out / f"{i}.json").exists()]
            before = deque()
            after = deque()

            def drain():
                seed, item = after.popleft()
                info, (pix, rest, vis) = item.result()
                inp = pack(pix, rest, vis, optics)
                np.savez(
                    out / f"{seed}.npz",
                    **{k: v.reshape(len(info), len(tests), *v.shape[1:]) for k, v in inp.items()},
                )
                save(out / f"{seed}.json", info)

            def advance():
                seed, item = before.popleft()
                parts, x = item.result()
                z, q = run(trackers, x)
                after.append((seed, pool.submit(finish, (folder, seed, parts, z, q, tests))))
                if len(after) >= 10:
                    drain()

            for i, seed in enumerate(todo):
                before.append((seed, pool.submit(first, (folder, seed))))
                if len(before) >= 10:
                    advance()
                if (i + 1) % 32 == 0:
                    print(name, i + 1, round(time.monotonic() - tic, 1), flush=True)
            while before:
                advance()
            while after:
                drain()
            infos = sum([json.loads((out / f"{i}.json").read_text()) for i in ids], [])
            save(out / "index.json", dict(tests=tests, code=sha(HERE / "reposo69.py"), rows=infos))
            print(
                name,
                len(infos),
                sum(r["nuevo"] == "ok" for r in infos),
                round(time.monotonic() - tic, 1),
                flush=True,
            )


if __name__ == "__main__":
    main()
