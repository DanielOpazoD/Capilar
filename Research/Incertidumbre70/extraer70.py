"""Reutilizar el seguimiento y la referencia precontacto del lector congelado."""

import json
import os
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import muestras69
import numpy as np
from capas66 import save, sha
from muestras69 import decoder, finish, first, load, pack, run

from banco70 import ROOT, SETS


def init():
    muestras69.ROOT = ROOT
    muestras69.init()


def groups(name):
    return ROOT / name, SETS[name]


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
