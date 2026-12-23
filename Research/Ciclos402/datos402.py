"""Datos para la clasificación independiente y el reloj de doble velocidad."""

import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from datos384 import pairs

HERE = Path(__file__).resolve().parent
V = HERE.parents[1] / "build/ciclos402"


def split(i, seed):
    if i < 6944:
        return "entrena"
    if i < 7784:
        return "verifica" if seed % 2 else "calibra"
    if i < 8744:
        return "entrena" if seed % 4 else "verifica"
    return "politica"


def observations(z, inp):
    import calidad397
    import local399
    import referencia392
    from datos378 import features

    return np.concatenate(
        (
            features(z, inp),
            referencia392.extract(z),
            calidad397.extract(z),
            local399.extract(z),
        ),
        axis=2,
    ).astype("f")


def expand(x, z):
    import optica403
    import restaurar402

    return np.concatenate(
        (x, optica403.extract(z), restaurar402.restore(x)), axis=2
    ).astype("f")


def historical():
    import banco400
    import torch
    from abiertos374 import simplify
    from datos396 import U, blocks
    from inferencia374 import batch

    torch.set_num_threads(1)
    rows = json.loads((U / "previos.json").read_text())
    x = np.load(U / "features.npy", mmap_mode="r")
    chunks = []
    j = 0
    for rr, inp, z in blocks():
        assert all(
            r["key"] == rows[j + i]["key"] and r["sha"] == rows[j + i]["sha"]
            for i, r in enumerate(rr)
        )
        if j >= 7784:
            for i, r in enumerate(rr):
                rows[j + i].update(crf=r["crf"], motion=r["motion"])
        chunks.append(expand(x[j : j + len(rr)], z))
        j += len(rr)
    assert j == 8744
    for tag in banco400.GROUPS:
        z = banco400.profiles(tag)
        inp = banco400.inputs(tag)
        chunks.append(expand(observations(z, inp), z))
        rows.extend(
            dict(simplify(r, f), motion=r["motion"], crf=r["crf"])
            for r, f in zip(banco400.read(tag), batch(inp), strict=True)
        )
    matrix = np.concatenate(chunks)
    assert len({r["key"] for r in rows}) == len(rows) == 9704
    assert matrix.shape == (9704, 38, 124) and np.isfinite(matrix).all()
    np.save(V / "features.npy", matrix)
    (V / "previos.json").write_text(json.dumps(rows, allow_nan=False))


def export():
    from tejido343 import realign

    rows = json.loads((V / "previos.json").read_text())
    x = np.load(V / "features.npy")
    counts = Counter(r["sha"] for r in rows)
    seen = set()
    d = {}
    stats = {}
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        if not r["latent"] or counts[r["sha"]] > 1 or not r["m"]["valid"]:
            continue
        key = split(i, int(r["seed"]))
        if key == "politica":
            continue
        groups[key].append(i)
    for k, idx in groups.items():
        rr = [rows[i] for i in idx]
        seeds = {r["seed"] for r in rr}
        assert not seeds & seen
        seen.update(seeds)
        match = pairs(
            [dict(r, light=(r["light"], r.get("crf"), r.get("motion"))) for r in rr]
        )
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
            np.save(V / "calibra.npy", idx)
            continue
        d[k + "_x"] = x[idx]
        d[k + "_label"] = np.asarray(labels, "f")
    assert set(groups) == {"entrena", "verifica", "calibra"}
    path = V / "nube/banco402.npz"
    np.savez_compressed(path, **d)
    card = {
        "input": sha256(path.read_bytes()).hexdigest(),
        "stats": stats,
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": {
            f: sha256((HERE / f).read_bytes()).hexdigest()
            for f in ["optica403.py", "restaurar402.py", "Pesos402.json"]
        },
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in d.items()},
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(stats, card["input"])


if __name__ == "__main__":
    historical()
    export()
