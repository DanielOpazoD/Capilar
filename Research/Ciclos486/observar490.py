"""Señales por archivo a partir de la malla transportada. No consulta la curva real."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import cv2
import numpy as np
from recentrar481 import realign
from rutas490 import WORK


def local(a, samples, surface):
    import estabilidad487, luz488, superficie468

    new, report = realign(samples, a)
    corrected = superficie468.estimate(new) if report["used"] else surface
    stability = estabilidad487.predict(corrected, new)
    light = luz488.predict(new)
    return dict(stability=stability, local=light), report


def one(args):
    key, a, surface = args
    with np.load(WORK / "local486" / (key + ".npz"), allow_pickle=False) as z:
        proof = z["sha"].item()
        samples = {k: z[k] for k in z.files if k not in ("summary", "sha")}
    result, d = local(a, samples or None, surface)
    return key, dict(result, recenter=d, sha=proof)


def hashes():
    return {
        f: sha256((Path(__file__).resolve().parent / f).read_bytes()).hexdigest()
        for f in ("estabilidad487.py", "luz488.py", "observar490.py")
    }


def prepare(tag):
    maps = json.loads((WORK / f"superficie490{tag}.json").read_text())
    path = json.loads((WORK / f"trayectoria490{tag}.json").read_text())
    start = hashes()
    with ProcessPoolExecutor(3, initializer=cv2.setNumThreads, initargs=(1,)) as pool:
        signals = dict(
            pool.map(one, [(k, path[k], v["surface"]) for k, v in maps.items()])
        )
    assert len(signals) == len(maps) and hashes() == start
    file = WORK / f"local{tag}.json"
    temp = file.with_suffix(".partial")
    temp.write_text(json.dumps(dict(hashes=start, signals=signals), allow_nan=False))
    temp.replace(file)
    print("zonas", tag, len(signals), flush=True)


def combine(tag):
    import torch, inferir489

    torch.set_num_threads(1)
    rows = json.loads((WORK / f"features{tag}.json").read_text())
    source = json.loads((WORK / f"local{tag}.json").read_text())
    assert source["hashes"] == hashes()
    with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as z:
        pred = inferir489.predict(z["x"])
    for r, p in zip(rows, pred, strict=True):
        d = source["signals"][r["key"]]
        assert d.pop("sha") == r["sha"] and d.pop("recenter") == r["recenter"]
        r.update(d, clock=p)
    f = WORK / f"lector{tag}.json"
    tmp = f.with_suffix(".partial")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(f)
    print("lector", tag, len(rows), flush=True)
    return rows


def wait(path):
    end = time.monotonic() + 2700
    while not path.is_file() or not path.stat().st_size:
        if time.monotonic() > end:
            raise TimeoutError(path)
        time.sleep(3)


if __name__ == "__main__":
    for tag in sys.argv[2:]:
        if sys.argv[1] == "zonas":
            wait(WORK / f"trayectoria490{tag}.json")
            prepare(tag)
        elif sys.argv[1] == "unir":
            wait(WORK / f"local{tag}.json")
            wait(WORK / f"features{tag}.json")
            wait(Path(__file__).resolve().parent / "nube/pesos/color15.npz")
            combine(tag)
        else:
            raise ValueError(sys.argv[1])
