"""Construir entradas reproducibles a partir de perfiles simulados abiertos."""

import csv
import json
from collections import Counter
from pathlib import Path

import banco372
import numpy as np
from abiertos374 import open_batches, simplify
from inferencia374 import batch
from matrices372 import sha
from perfiles366 import NEWNAMES, TAGS, B, get
from politica375 import evaluate
from tejido343 import realign

HERE = Path(__file__).resolve().parent
Y = HERE.parents[1] / "build/ciclos378"
W = Y.parent / "ciclos372"


def features(z, inputs):
    from luz378 import extract

    x, v = inputs["std"]
    data = np.concatenate(
        [x, np.broadcast_to(v[:, None], (len(x), 38, 10)), extract(z)], axis=2
    ).astype("f")
    assert data.shape == (len(x), 38, 56) and np.isfinite(data).all()
    return data


def inherited(r):
    return evaluate(r["old"], r["m"], r["p"], r["e"], r["f"])[0]["final"]


def build():
    import torch

    torch.set_num_threads(1)
    with (HERE.parent / "Ciclos372/Evaluacion376.csv").open() as f:
        reference = {r["key"]: r for r in csv.DictReader(f)}
    existing = json.loads((W / "abiertos.json").read_text())
    assert len(existing) == 5264
    for tag in NEWNAMES:
        for r, f in zip(banco372.read(tag), batch(banco372.inputs(tag)), strict=True):
            a = simplify(r, f)
            ref = reference[r["key"]]
            pred = inherited(a)
            assert a["sha"] == ref["sha"] and bool(pred) == bool(ref["final_side"])
            if pred:
                assert (
                    pred["side"] == int(ref["final_side"])
                    and abs((pred["t"] or 0) - float(ref["final_t"] or 0)) < 1e-4
                )
            existing.append(a)
    assert len(existing) == 6104 == len({r["key"] for r in existing})
    (Y / "previos.json").write_text(json.dumps(existing, allow_nan=False))


def batches():
    source = TAGS + NEWNAMES + NEWNAMES
    for j, (rr, inputs) in enumerate(open_batches()):
        k = source[j]
        if j < len(TAGS) + 3:
            rr0, z = get(k)
            assert all(a["key"] == b["key"] for a, b in zip(rr, rr0, strict=True))
        else:
            from preparar355 import digest

            with np.load(B / "repeticion" / f"perfil_{k}.npz", allow_pickle=False) as q:
                assert q["proof"].item() == digest(rr)
                z = {a: q[a] for a in q if a != "proof"}
        yield rr, inputs, z
    for tag in NEWNAMES:
        yield banco372.read(tag), banco372.inputs(tag), banco372.profiles(tag)


def export():
    rows = json.loads((Y / "previos.json").read_text())
    counts = Counter(r["sha"] for r in rows)
    samples = []
    j = 0
    for rr, inputs, z in batches():
        for r, x in zip(rr, features(z, inputs), strict=True):
            a = rows[j]
            assert a["key"] == r["key"] and a["sha"] == r["sha"]
            j += 1
            samples.append(x)
    assert j == 6104
    data = np.asarray(samples, "f")
    np.save(Y / "features.npy", data)
    stats = {}
    d = {}
    groups = []
    for k in ["entrena", "verifica", "calibra"]:
        indices = []
        labels = []
        seeds = set()
        for i, r in enumerate(rows):
            if not r["latent"]:
                continue
            if i < 5264:
                group = "entrena"
            else:
                group = "verifica" if int(r["seed"]) % 2 else "calibra"
            if group != k:
                continue
            seeds.add(r["seed"])
            if counts[r["sha"]] > 1 or not r["m"]["valid"]:
                continue
            t = r["T"] or 0
            v = inherited(r)
            error = 0
            if v:
                if not t or v["at"] < t + r["start"]:
                    error = 3
                elif v["side"] != (1 if t >= 8 else -1):
                    error = 2
                elif v["t"] is not None and abs(v["t"] - t) >= 0.5:
                    error = 1
            indices.append(i)
            labels.append(
                [
                    t,
                    int(r["case"] == "detenida"),
                    error,
                    *realign(r["latent"], r["m"]["start"] - r["start"]),
                ]
            )
        assert not any(seeds & s for s in groups)
        groups.append(seeds)
        stats[k] = {
            "hands": len(seeds),
            "used": len(indices),
            "errors": dict(Counter(a[2] for a in labels)),
        }
        if k == "calibra":
            np.save(Y / "calibra.npy", indices)
            continue
        d[k + "_x"] = data[indices]
        d[k + "_label"] = np.array(labels, "f")
    fn = Y / "nube/banco378.npz"
    np.savez_compressed(fn, **d)
    card = {
        "input": sha(fn),
        "stats": stats,
        "source": sha(Path(__file__)),
        "light": sha(HERE / "luz378.py"),
        "hashes": {
            k: __import__("hashlib").sha256(a.tobytes()).hexdigest()
            for k, a in d.items()
        },
    }
    print(stats)
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")


if __name__ == "__main__":
    import sys

    if "build" in sys.argv:
        build()
    else:
        export()
