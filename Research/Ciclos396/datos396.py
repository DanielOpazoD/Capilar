"""Datos para la clasificación independiente y el reloj de doble velocidad."""

import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from datos384 import pairs

HERE = Path(__file__).resolve().parent
U = HERE.parents[1] / "build/ciclos396"
Z = U.parent / "ciclos390"


def historical():
    import banco390
    import torch
    from abiertos374 import simplify
    from datos378 import features
    from inferencia374 import batch

    torch.set_num_threads(1)
    rows = json.loads((Z / "previos.json").read_text())
    xs = [np.load(Z / "basic.npy")]
    for k in banco390.GROUPS:
        inp = banco390.inputs(k)
        xs.append(features(banco390.profiles(k), inp))
        rows.extend(
            simplify(r, f) for r, f in zip(banco390.read(k), batch(inp), strict=True)
        )
    assert len(rows) == len({r["key"] for r in rows}) == 8744
    (U / "previos.json").write_text(json.dumps(rows, allow_nan=False))
    np.save(U / "basic.npy", np.concatenate(xs))
    print("Abiertos", len(rows))


def blocks():
    import banco378
    import banco384
    import banco390
    from datos378 import batches

    yield from batches()
    for mod in (banco378, banco384, banco390):
        for k in mod.GROUPS:
            yield mod.read(k), mod.inputs(k), mod.profiles(k)


def extract():
    import local399
    from datos378 import features
    from referencia392 import extract as reference

    import calidad397

    rows = json.loads((U / "previos.json").read_text())
    x = np.load(U / "basic.npy")
    chunks = []
    j = 0
    for rr, inp, z in blocks():
        assert all(
            r["sha"] == rows[j + i]["sha"] and r["key"] == rows[j + i]["key"]
            for i, r in enumerate(rr)
        )
        assert np.allclose(features(z, inp), x[j : j + len(rr)], atol=1e-5)
        chunks.append(
            np.concatenate(
                [reference(z), calidad397.extract(z), local399.extract(z)], axis=-1
            )
        )
        j += len(rr)
    xx = np.concatenate([x, np.concatenate(chunks)], axis=-1).astype("f")
    assert j == 8744 and xx.shape == (8744, 38, 96) and np.isfinite(xx).all()
    np.save(U / "features.npy", xx)


def split(i, seed):
    if i < 6944:
        return "entrena"
    if i < 7784:
        return "verifica" if seed % 2 else "calibra"
    j = (seed % 1000) - 1
    return "verifica" if (j % 6 + j // 6) % 2 else "calibra"


def export():
    from tejido343 import realign

    rows = json.loads((U / "previos.json").read_text())
    x = np.load(U / "features.npy")
    counts = Counter(r["sha"] for r in rows)
    seen = set()
    d = {}
    stats = {}
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        if not r["latent"] or counts[r["sha"]] > 1 or not r["m"]["valid"]:
            continue
        key = split(i, int(r["seed"]))
        groups[key].append(i)
    for k, idx in groups.items():
        rr = [rows[i] for i in idx]
        seeds = {r["seed"] for r in rr}
        assert not seeds & seen
        seen.update(seeds)
        match = pairs(rr)
        labels = []
        for j, r in enumerate(rr):
            delta = r["m"]["start"] - r["start"]
            labels.append(
                [
                    r["T"] or 0,
                    int(r["case"] == "detenida"),
                    int(r["family"] == "doble"),
                    *realign(r["latent"], delta),
                    match[j],
                ]
            )
        stats[k] = {
            "used": len(rr),
            "hands": len(seeds),
            "paired": int((match >= 0).sum() // 2),
            "double": sum(v[2] for v in labels),
        }
        if k == "calibra":
            np.save(U / "calibra.npy", idx)
            continue
        d[k + "_x"] = x[idx]
        d[k + "_label"] = np.asarray(labels, "f")
    assert set(groups) == {"entrena", "verifica", "calibra"}
    path = U / "nube/banco396.npz"
    np.savez_compressed(path, **d)
    card = {
        "input": sha256(path.read_bytes()).hexdigest(),
        "stats": stats,
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": {
            f: sha256((HERE / f).read_bytes()).hexdigest()
            for f in ["calidad397.py", "local399.py", "Pesos399.json"]
        },
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in d.items()},
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(stats, card["input"])


if __name__ == "__main__":
    import sys

    if "historical" in sys.argv:
        historical()
    else:
        extract()
        export()
