from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os, sys, json
from hashlib import sha256
import numpy as np
from grupos544 import WORK as PRIOR, root, GROUPS, TRAIN, DEV
from sensor534 import read

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/huella545"
NEW = range(31090001, 31090097)
SEEDS = {
    k: [s for name in group for s in GROUPS[name]]
    for k, group in [("spatial", ["val"]), ("fit", TRAIN), ("cal", DEV + ["r1", "r2"])]
}
SEEDS["test"] = list(NEW)


def run(s):
    from malla545 import extract

    dst = WORK / f"data/{s}.npz"
    if dst.exists():
        return s
    bank = WORK / "banco" if s in NEW else root(s)
    rows = json.loads((bank / f"meta/{s}.json").read_text())
    rng = np.random.default_rng([s, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    meta = []
    xs = []
    rgb = []
    desc = []
    positions = []
    for r in rows:
        path = bank / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        h = round(r["start"] * 30)
        v = read(path, h - pre, h + post)
        assert len(v[0]) == pre + post + 1
        x, z, a, d, p = extract(*v)
        meta.append(
            dict(
                **z,
                pre=pre / 30,
                post=post / 30,
                **{
                    k: r[k]
                    for k in "seed key case T crf light motion glove neighbor contrast fingers family limit".split()
                },
            )
        )
        xs.append(x)
        rgb.append(a[:85])
        desc.append(d)
        positions.append(p[:85])
    # Muestras a partir de 0,233 s. Si el inicio es erróneo no usamos más allá del material almacenado.
    np.savez_compressed(
        dst,
        x=xs,
        raw=np.array(rgb, "f"),
        desc=desc,
        xy=positions,
        meta=json.dumps(meta),
    )
    return s


def init():
    import torch

    torch.set_num_threads(1)


if __name__ == "__main__":
    (WORK / "data").mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "6")), initializer=init) as pool:
        for q in pool.map(run, [s for k in sys.argv[1:] for s in SEEDS[k]]):
            print(q, flush=True)
