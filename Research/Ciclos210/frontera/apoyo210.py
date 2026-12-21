"""Precargar parte de los registros cuando queden procesadores disponibles."""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from frontera210 import ROOT, init


def render(job):
    path, guard = job
    home = path.parents[2]
    target = home / "registro" / (path.stem + ".npz")
    if target.exists() or guard.exists():
        return 0
    import preparar_extra

    with TemporaryDirectory(dir=home) as tmp:
        folder = Path(tmp)
        (folder / "registro").mkdir()
        preparar_extra.WORK = folder
        preparar_extra.process(path)
        try:
            os.link(folder / "registro" / target.name, target)
        except FileExistsError:
            return 0
    return 1


def tasks(group, part):
    home = ROOT / group
    rows = json.loads((home / "Manifiesto.json").read_text())
    native = json.loads((ROOT / "frontera/Manifiesto.json").read_text())
    keys = [r["key"] for r, a in zip(rows, native, strict=True) if r["crf"] != a["crf"]]
    for i in reversed(range(part, len(keys), 2)):
        # El proceso principal avanza desde el principio. Dejarle el último bloque común.
        guard = home / "registro" / (keys[max(0, i - 20)] + ".npz")
        yield home / "reto/clips" / (keys[i] + ".mp4"), guard


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", type=int, choices=(0, 1))
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=2)
    args = p.parse_args()
    with ProcessPoolExecutor(args.workers, initializer=init) as pool:
        for g in ("fuerte", "fina"):
            added = 0
            for i, n in enumerate(pool.map(render, tasks(g, args.part)), 1):
                added += n
                if i % 12 == 0:
                    print(g, i, added, flush=True)
            print("fin", g, added, flush=True)
