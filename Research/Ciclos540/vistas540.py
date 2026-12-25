from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from grupos544 import root, GROUPS, WORK
from sensor534 import read
from trayecto540 import trajectory


def views(s):
    out = WORK / f"views/{s}.npz"
    if out.exists():
        return s
    rows = json.loads((root(s) / f"meta/{s}.json").read_text())
    pre = int(np.random.default_rng([s, 528]).integers(34, 57))
    x = []
    frames = []
    for r in rows:
        h = round(r["start"] * 30)
        _, f, t = read(root(s) / "clips" / (r["key"] + ".mp4"), h - pre, h + 30)
        p, i, j, q = trajectory(f, t)
        x.append(p)
        frames.append(j - pre)
    np.savez_compressed(out, images=np.stack(x), steps=frames)
    return s


if __name__ == "__main__":
    (WORK / "views").mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        for s in pool.map(views, [s for k in ("a", "b", "val") for s in GROUPS[k]]):
            print(s)
