"""Reproducir 538 y su veto en las manos nuevas, conservando trayectoria para la auditoría."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
import numpy as np
import json
from grupos544 import WORK, root, GROUPS, TEST
from extraer543 import geometry
from sensor534 import read
from identidad538 import identity
import malla535


def one(s):
    dst = WORK / f"prev/{s}.npz"
    if dst.exists():
        return s
    rows = json.loads((root(s) / f"meta/{s}.json").read_text())
    rng = np.random.default_rng([s, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    xs = []
    meta = []
    truth = []
    for r in rows:
        p = root(s) / "clips" / (r["key"] + ".mp4")
        assert sha256(p.read_bytes()).hexdigest() == r["sha"]
        h = round(r["start"] * 30)
        native, f, t = read(p, h - pre, h + 150)
        mesh = malla535.mesh
        deltas = []

        def observe(*args):
            z = mesh(*args)
            deltas.append(z[0])
            return z

        with patch.object(malla535, "mesh", observe):
            a, z = malla535.sample(native, f, t)
        loc = identity(f, t, z)
        m = dict(**z, veto=loc["veto"], key=r["key"], pre=pre / 30, post=post / 30)
        xy = np.zeros((144, 25, 2), "f")
        xy[a[:, 140] > 0] = (
            np.array(z["center"]) * [108, 192]
            + malla535.GRID[:25] * (z["rad"] * 108)
            + np.array(deltas)[:, :25]
        )
        xs.append(a)
        meta.append(m)
        truth.append(xy)
    np.savez_compressed(
        dst, x=np.stack(xs), coords=np.stack(truth), meta=json.dumps(meta)
    )
    return s


def replay():
    from sellar538 import verify
    from diagnostico538 import pack
    from lector538 import limits
    from decision538 import decide

    verify()
    x = []
    meta = []
    truth = []
    for s in [s for k in TEST for s in GROUPS[k]]:
        with (
            np.load(WORK / f"prev/{s}.npz") as f,
            np.load(WORK / f"masks/{s}.npz") as z,
        ):
            m = json.loads(str(f["meta"]))
            x.append(f["x"])
            meta += m
            masks = z["masks"]
            steps = z["steps"]
            for a, xy, r in zip(f["x"], f["coords"], m):
                truth.append(geometry(a, xy, r, masks, steps))
    x = np.concatenate(x)
    cuts = limits()
    mat = pack(x, meta)
    prev = np.array(
        [
            [
                np.nan if m["veto"] else decide(v, cuts)["538"] or np.nan
                for m, v in zip(meta, part)
            ]
            for part in mat
        ]
    )
    np.savez_compressed(
        WORK / "baseline.npz",
        pred=prev,
        meta=json.dumps(meta),
        audit=truth,
        t=x[:, :, 140],
    )


if __name__ == "__main__":
    (WORK / "prev").mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        for s in pool.map(one, [s for k in TEST for s in GROUPS[k]]):
            print(s, flush=True)
