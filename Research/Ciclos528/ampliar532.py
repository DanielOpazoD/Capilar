import sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from banco532 import b
from optica528 import read
from reposo532 import compare
from rutas532 import WORK


def one(seed):
    out = WORK / f"rest/{seed}.npz"
    if out.exists():
        return seed
    meta = json.loads(str(np.load(WORK / f"features/{seed}.npz")["meta"]))
    ref = []
    for r, raw in zip(meta, json.loads((b.ROOT / f"meta/{seed}.json").read_text())):
        assert r["key"] == raw["key"] and raw["start"] - r["pre"] > 0.5
        p = b.ROOT / "clips" / (r["key"] + ".mp4")
        u = round((raw["start"] + r["available"]) * 30)
        f, t = read(p, 0, u)
        assert len(f) == u + 1
        ref.append(compare(f, r))
    np.savez_compressed(out, ref=np.stack(ref))
    return seed


if __name__ == "__main__":
    (WORK / "rest").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for s in pool.map(one, [s for g in sys.argv[1:] for s in b.GROUPS[g]]):
            print(s, flush=True)
