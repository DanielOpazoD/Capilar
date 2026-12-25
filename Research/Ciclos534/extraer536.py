import json, sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import numpy as np
from rutas538 import WORK
from sensor534 import read
from malla535 import sample

GROUPS = {
    name: range(31074001 + 1000 * i, 31074001 + 1000 * i + n)
    for i, (name, n) in enumerate(
        [
            ("A", 72),
            ("B", 72),
            ("val", 24),
            ("dev", 24),
            ("d1", 24),
            ("d2", 24),
            ("d3", 24),
            ("test", 24),
            ("t2", 24),
            ("t3", 24),
        ]
    )
}


def root(seed):
    return (WORK if seed >= 31081001 else WORK.parent / "ciclos528") / "banco"


def one(seed):
    path = WORK / f"features/{seed}.npz"
    if path.exists():
        return seed
    b = root(seed)
    rows = json.loads((b / f"meta/{seed}.json").read_text())
    rng = np.random.default_rng([seed, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    meta = []
    xs = []
    for row in rows:
        p = b / "clips" / (row["key"] + ".mp4")
        assert sha256(p.read_bytes()).hexdigest() == row["sha"]
        h = round(row["start"] * 30)
        video = read(p, h - pre, h + 150)
        assert len(video[0]) == pre + 151
        a, z = sample(*video)
        xs.append(a)
        meta.append(
            dict(
                **{
                    k: row[k]
                    for k in "seed key T case limit target fingers motion family glove crf contrast light".split()
                },
                pre=pre / 30,
                post=post / 30,
                **z,
            )
        )
    assert [m["crf"] for m in meta] == [0, 18, 28] * 3
    np.savez_compressed(path, x=np.stack(xs), meta=json.dumps(meta))
    return seed


if __name__ == "__main__":
    (WORK / "features").mkdir(exist_ok=True)
    with ProcessPoolExecutor(9) as pool:
        for seed in pool.map(one, [s for k in sys.argv[1:] for s in GROUPS[k]]):
            print(seed, flush=True)
