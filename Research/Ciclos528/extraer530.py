from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json, sys
import numpy as np
from banco532 import b
from optica528 import read
from rutas532 import WORK
from tejido529 import sample


def one(seed):
    path = WORK / f"features/{seed}.npz"
    if path.exists():
        return seed
    rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
    rng = np.random.default_rng([seed, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    obs = []
    info = []
    for r in rows:
        p = b.ROOT / "clips" / (r["key"] + ".mp4")
        assert sha256(p.read_bytes()).hexdigest() == r["sha"]
        h = round(30 * r["start"])
        f, t = read(p, h - pre, h + post)
        assert len(f) == pre + post + 1 and abs(t[-1] - (pre + post) / 30) < 0.001
        a, z = sample(f, t)
        obs.append(a)
        info.append(
            dict(
                **{
                    k: r[k]
                    for k in [
                        "key",
                        "seed",
                        "case",
                        "T",
                        "crf",
                        "family",
                        "light",
                        "target",
                        "fingers",
                        "motion",
                        "contrast",
                        "glove",
                        "limit",
                        "sha",
                    ]
                },
                **z,
                pre=pre / 30,
                available=post / 30,
            )
        )
    assert [r["crf"] for r in rows] == [0, 18, 28] * 3
    np.savez_compressed(path, x=np.stack(obs), meta=json.dumps(info))
    return seed


if __name__ == "__main__":
    (WORK / "features").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for n in pool.map(one, [i for tag in sys.argv[1:] for i in b.GROUPS[tag]]):
            print(n, flush=True)
