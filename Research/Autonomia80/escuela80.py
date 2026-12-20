"""Aprendizaje sobre películas sintéticas de 74, sin material personal."""

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from atlas80 import HOME, observe

ROOT = HOME.parent / "r74"


def sample(pair):
    group, r = pair
    path = ROOT / group / "clips" / (r["key"] + ".mp4")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha"]
    dest = HOME / "escuela" / (r["key"] + ".npz")
    if not dest.exists():
        a, s = observe(path)
        label = [
            float(a is not None),
            float(r["T"] is not None),
            r["T"] + r["start"] - s if r["T"] and s is not None else 0,
        ]
        if a is None:
            a = np.zeros((39, 150, 4), "e")
        np.savez(dest, x=a, label=np.array(label, dtype="f"))
    return dest


def build():
    (HOME / "escuela").mkdir(exist_ok=True)
    payload = {}
    with ProcessPoolExecutor(7) as pool:
        for g, n in [("entrena", 320), ("verifica", 64)]:
            rows = json.loads((ROOT / (g + ".json")).read_text())
            assert len(rows) == 6 * n
            for j in range(0, len(rows), 6):
                r = rows[j : j + 6]
                assert len({v["seed"] for v in r}) == 1
                assert r[0]["T"] == r[4]["T"] and r[2]["T"] == r[5]["T"]
            x = []
            labs = []
            for i, k in enumerate(
                pool.map(sample, [(g, r) for r in rows], chunksize=3), 1
            ):
                with np.load(k) as f:
                    x.append(f["x"])
                    labs.append(f["label"])
                if i % 120 == 0:
                    print(g, i, flush=True)
            payload[g + "_x"] = np.stack(x)
            payload[g + "_label"] = np.stack(labs)
            print(g, np.sum(payload[g + "_label"][:, 0]), flush=True)
    np.savez_compressed(HOME / "tmp80.npz", **payload)
    (HOME / "tmp80.npz").replace(HOME / "banco80.npz")


if __name__ == "__main__":
    build()
