"""Generación, extracción y sello de disponibilidad por banco independiente."""

import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from time import monotonic

import numpy as np
import peliculas82 as base

from sets102 import SETS, C, save


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def init():
    base.init()
    import latente83

    latente83.GROUPS = ("prueba", "testigo")


def hand(args):
    import capturar82
    import latente83

    cycle, arm, seed = args
    root = C / cycle
    base.ROOT = base.sim.ROOT = capturar82.HOME = root
    base.SETS = SETS[cycle]
    where = root / arm / f"{seed}.json"
    if not where.exists():
        assert base.sim.work((arm, seed)) == seed
    rows = json.loads(where.read_text())
    assert len(rows) == 10
    for j, r in enumerate(rows):
        assert (r["seed"], r["index82"]) == (seed, j)
        path = root / arm / "clips" / (r["key"] + ".mp4")
        capturar82.process((path, r["sha"]))
    keys, d, valid, _ = latente83.export_hand((arm, seed))
    assert np.isfinite(d).all() and not d[~valid].any()
    return arm, seed, keys, d


def seal(cycle, blocks, prior):
    root = C / cycle
    keys = []
    latent = []
    sha = {}
    for arm, seeds in SETS[cycle].items():
        rows = []
        for seed in seeds:
            batch = json.loads((root / arm / f"{seed}.json").read_text())
            ids, curves = blocks[arm, seed]
            assert ids == [r["key"] for r in batch]
            rows.extend(batch)
            keys.extend(ids)
            latent.extend(curves)
            for r in batch:
                assert r["key"] not in prior[0] and r["sha"] not in prior[1]
                prior[0].add(r["key"])
                prior[1].add(r["sha"])
                raw = root / "raw" / (r["key"] + ".npz")
                with np.load(raw, allow_pickle=False) as f:
                    assert set(f.files) == {"x", "event", "digest", "start"}
                    assert f["digest"].item() == r["sha"]
                    assert f["x"].shape in ((39, 150, 4), (0,))
                    assert f["event"].shape in ((3,), (0,))
                    assert all(np.isfinite(f[k]).all() for k in ("x", "event", "start"))
        manifest = root / f"{arm}.json"
        if not manifest.exists():
            base.publish(manifest, rows)
        assert json.loads(manifest.read_text()) == rows
        sha[manifest.name] = digest(manifest)
    n = 960 if cycle == "107" else 480
    assert len(keys) == n and set(keys) == {
        p.stem for p in (root / "raw").glob("*.npz")
    }
    d = np.stack(latent)
    assert d.shape == (n, 38) and d.dtype == np.float32
    ref = root / "referencia.npz"
    if not ref.exists():
        tmp = root / "temporal.npz"
        np.savez(tmp, keys=keys, d=d)
        tmp.replace(ref)
    with np.load(ref, allow_pickle=False) as x:
        np.testing.assert_array_equal(x["d"], d)
        assert x["keys"].tolist() == keys
    sha[ref.name] = digest(ref)
    stamp = {
        "cycle": int(cycle),
        "hands": n // 10,
        "videos": n,
        "raw": n,
        "sha256": sha,
    }
    file = root / "ready.json"
    if not file.exists():
        base.publish(file, stamp)
    assert json.loads(file.read_text()) == stamp


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    save()
    start = monotonic()
    prior = (set(), set())
    with ProcessPoolExecutor(12, initializer=init) as pool:
        for cycle, arms in SETS.items():
            root = C / cycle
            (root / "raw").mkdir(exist_ok=True, parents=True)
            for arm in arms:
                (root / arm / "clips").mkdir(exist_ok=True, parents=True)
            jobs = [
                pool.submit(hand, (cycle, arm, s))
                for arm, seeds in arms.items()
                for s in seeds
            ]
            blocks = {}
            for i, job in enumerate(as_completed(jobs), 1):
                arm, seed, keys, curves = job.result()
                blocks[arm, seed] = (keys, curves)
                if i == 1 or i % 4 == 0:
                    print(cycle, i, round(monotonic() - start, 1), flush=True)
            seal(cycle, blocks, prior)
            print("READY", cycle, round(monotonic() - start, 1), flush=True)


if __name__ == "__main__":
    main()
