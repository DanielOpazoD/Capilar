"""Comparador histórico bloqueado, reevaluado sobre los mismos recortes principales."""

import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from rutas538 import WORK, HERE
from extraer536 import GROUPS, root
from optica528 import read
from tejido529 import sample


def extract(seed):
    rng = np.random.default_rng([seed, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    xs = []
    info = []
    b = root(seed)
    for r in json.loads((b / f"meta/{seed}.json").read_text()):
        h = round(30 * r["start"])
        a, z = sample(*read(b / "clips" / (r["key"] + ".mp4"), h - pre, h + post))
        xs.append(a)
        info.append({**z, "key": r["key"]})
    return np.array(xs), info


def baseline():
    with ProcessPoolExecutor(5) as pool:
        parts = list(
            pool.map(extract, [s for g in ["test", "t2", "t3"] for s in GROUPS[g]])
        )
    x = np.concatenate([a for a, m in parts])
    info = sum([m for a, m in parts], [])
    from sellar532 import verify
    from politica532 import run

    verify()
    out = run(x, info)
    np.savez_compressed(WORK / "anterior.npz", x=x, meta=json.dumps(info))
    (WORK / "anterior.json").write_text(
        json.dumps(
            [
                dict(key=m["key"], t=v["primary"], onset=m["onset"])
                for v, m in zip(out, info)
            ],
            default=float,
        )
    )


def twins():
    indices = json.loads((HERE.parent / "Ciclos528/Gemelos532.json").read_text())
    with np.load(HERE.parent / "Ciclos528/Examen532.npz") as f:
        meta = json.loads(str(f["meta"]))
    for v in indices:
        i = v["index"]
        r = meta[i]
        with np.load(WORK / f"features/{r['seed']}.npz") as f:
            a = f["x"]
            m = json.loads(str(f["meta"]))
        j = i % 9
        assert r["key"] == m[j]["key"]
        pair = a[[j, j + 3]].copy()
        for p, h in zip(pair, [j, j + 3]):
            p[p[:, 140] + m[h]["onset"] - m[h]["pre"] > r["available"] + 1e-5] = 0
        v["new"] = bool(np.any(pair[0, :, :99] != pair[1, :, :99]))
        v["difference"] = float(np.max(abs(pair[0, :, :99] - pair[1, :, :99])))
    (HERE / "Gemelos536.json").write_text(json.dumps(indices, indent=2) + "\n")


if __name__ == "__main__":
    baseline()
