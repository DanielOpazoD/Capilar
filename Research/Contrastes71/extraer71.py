"""Mismas ventanas para la referencia y para la correspondencia de alta resolución."""

import json
import os
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import banco70 as previous
import muestras69
import numpy as np
from capas66 import save, sha
from muestras69 import decoder, first, load, pack, run
from reposo69 import points

from banco71 import ROOT, SETS
from textura71 import extract


def init():
    muestras69.ROOT = ROOT
    muestras69.init()


def groups(name):
    if name.startswith("70-"):
        return previous.ROOT / name[3:], previous.SETS[name[3:]]
    return ROOT / name, SETS[name]


def finish(job):
    folder, seed, parts, zz, qq, tests = job
    records = json.loads((folder / f"{seed}.json").read_text())
    info = []
    vals = []
    for r, s, z, q in zip(records, parts, zz, qq, strict=True):
        rec = dict(key=r["key"])
        path = ROOT / "temp" / (r["key"] + ".npy")
        item = s
        if not isinstance(s, str):
            t, seg = s
            x = np.load(path, allow_pickle=False, mmap_mode="r")
            item = points(t, x, seg, z, q)
            rec.update({k: v for k, v in seg.items() if k != "ids"})
            del x
            path.unlink()
        if isinstance(item, str):
            rec["nuevo"] = item
            vals.append(
                (
                    np.zeros((52, 40, 3), "f"),
                    np.zeros((40, 3), "f"),
                    np.zeros((38, 13), "f"),
                    np.zeros((38, 13, 20), "f"),
                )
            )
        else:
            rec.update(
                nuevo="ok",
                stable=item["stable"],
                delta=item["delta"],
                support=item["support"],
                origin=item["origin"].tolist(),
            )
            native = extract(folder / "clips" / (r["key"] + ".mp4"), seg, item)
            vals.append((*muestras69.inputs(item), native))
        info.append(rec)
    return info, [np.stack(a) for a in zip(*vals, strict=True)]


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
            tests = ["nuevo"]
            todo = [i for i in ids if not (out / f"{i}.json").exists()]
            before = deque()
            after = deque()

            def drain():
                seed, item = after.popleft()
                info, (pix, rest, vis, native) = item.result()
                inp = dict(**pack(pix, rest, vis, optics), native=native)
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
                if len(after) >= 7:
                    drain()

            for i, seed in enumerate(todo):
                before.append((seed, pool.submit(first, (folder, seed))))
                if len(before) >= 7:
                    advance()
                if (i + 1) % 32 == 0:
                    print(name, i + 1, round(time.monotonic() - tic, 1), flush=True)
            while before:
                advance()
            while after:
                drain()
            infos = sum([json.loads((out / f"{i}.json").read_text()) for i in ids], [])
            save(
                out / "index.json",
                dict(tests=tests, code=sha(muestras69.HERE / "reposo69.py"), rows=infos),
            )
            print(
                name,
                len(infos),
                sum(r["nuevo"] == "ok" for r in infos),
                round(time.monotonic() - tic, 1),
                flush=True,
            )


if __name__ == "__main__":
    main()
