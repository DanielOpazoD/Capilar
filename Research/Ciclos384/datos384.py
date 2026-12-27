"""Genera pares verificados solo para aprendizaje. Los índices nunca son entradas."""

from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

HERE = Path(__file__).resolve().parent
Y = HERE.parents[1] / "build/ciclos384"
W = Y.parent / "ciclos378"


def build():
    import banco378
    import torch
    from abiertos374 import simplify
    from inferencia374 import batch
    from datos378 import features

    torch.set_num_threads(1)
    rows = json.loads((W / "previos.json").read_text())
    xs = [np.load(W / "features.npy", allow_pickle=False)]
    assert len(rows) == len(xs[0]) == 6104
    for tag in banco378.GROUPS:
        inp = banco378.inputs(tag)
        xs.append(features(banco378.profiles(tag), inp))
        rows.extend(
            simplify(r, f) for r, f in zip(banco378.read(tag), batch(inp), strict=True)
        )
    x = np.concatenate(xs).astype("f")
    assert len(rows) == len({r["key"] for r in rows}) == 6944 and x.shape == (
        6944,
        38,
        56,
    )
    assert np.isfinite(x).all()
    (Y / "previos.json").write_text(json.dumps(rows, allow_nan=False))
    np.save(Y / "features.npy", x)


def pairs(rows):
    # Igualar la cinética previa a la parada, no simplemente la duración próxima.
    groups = defaultdict(list)
    for j, r in enumerate(rows):
        groups[r["seed"], r["light"], r["family"]].append(j)
    indices = np.full(len(rows), -1, dtype=int)
    for keys in groups.values():
        for j in keys:
            r = rows[j]
            if r["case"] != "detenida":
                continue
            ref = np.array(r["latent"])
            for i in keys:
                a = rows[i]
                if not a["T"] or a["sha"] == r["sha"]:
                    continue
                expected = np.maximum(a["latent"], ref.min())
                if np.max(abs(expected - ref)) > 2e-5:
                    continue
                if not np.any(expected > np.asarray(a["latent"]) + 0.001):
                    continue
                if indices[i] >= 0 or indices[j] >= 0:
                    continue
                indices[i] = j
                indices[j] = i
                break
    return indices


def export():
    from tejido343 import realign

    rows = json.loads((Y / "previos.json").read_text())
    x = np.load(Y / "features.npy", allow_pickle=False)
    counts = Counter(r["sha"] for r in rows)
    groups = defaultdict(list)
    seen = set()
    d = {}
    stats = {}
    for i, r in enumerate(rows):
        if not r["latent"] or counts[r["sha"]] > 1 or not r["m"]["valid"]:
            continue
        key = "entrena" if i < 6104 else "verifica" if int(r["seed"]) % 2 else "calibra"
        groups[key].append(i)
    assert len(groups) == 3
    for k, idx in groups.items():
        rr = [rows[i] for i in idx]
        seeds = {r["seed"] for r in rr}
        assert not seeds & seen
        seen.update(seeds)
        match = pairs(rr)
        labels = []
        for j, r in enumerate(rr):
            labels.append(
                [
                    r["T"] or 0,
                    int(r["case"] == "detenida"),
                    int(r["family"] == "doble"),
                    *realign(r["latent"], r["m"]["start"] - r["start"]),
                    match[j],
                ]
            )
        stats[k] = dict(
            used=len(rr),
            hands=len(seeds),
            paired=int((match >= 0).sum() // 2),
            double=sum(v[2] for v in labels),
        )
        if k == "calibra":
            np.save(Y / "calibra.npy", idx)
            continue
        d[k + "_x"] = x[idx]
        d[k + "_label"] = np.asarray(labels, "f")
    assert stats["entrena"]["paired"] >= 200
    path = Y / "nube/banco384.npz"
    np.savez_compressed(path, **d)
    card = {
        "input": sha256(path.read_bytes()).hexdigest(),
        "stats": stats,
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in d.items()},
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(stats)


if __name__ == "__main__":
    build()
    export()
