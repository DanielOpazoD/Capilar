"""Vincular las ocho vistas sintéticas por mano, sin aportar metadatos al modelo."""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
OLD = "60f5e72fef74f073880de64d09586d5677955d9fb8e443b6427d5b56b4ea290d"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def align(y, keys, seeds, plan, offset):
    out = np.full((len(keys), 8), -1, dtype="f")
    lookup = {k: i for i, k in enumerate(keys)}
    assert len(lookup) == len(keys)
    seen = set()
    for j in range(0, len(plan), 8):
        group = plan[j : j + 8]
        seed = group[0]["seed"]
        assert seed not in seen and {r["seed"] for r in group} == {seed}
        seen.add(seed)
        if any(r["key"] not in lookup for r in group):
            continue
        ids = np.array([lookup[r["key"]] for r in group])
        assert (seeds[ids] == seed).all()
        assert [r["arm90"] for r in group] == [
            s for s in ("limpio", "luz", "movimiento", "ambos") for _ in (0, 1)
        ]
        assert [r["T"] is None for r in group] == [False, True] * 4
        assert all(r["schedule90"] == group[0]["schedule90"] for r in group)
        full = ids + offset
        np.testing.assert_array_equal(y[full, 0], [1, 0] * 4)
        np.testing.assert_array_equal(y[full[::2], 2], full[1::2])
        assert (y[full, 5] == 1).all()
        for t in (0, 1):
            for k in range(t + 2, 8, 2):
                np.testing.assert_array_equal(y[full[k], 4:44], y[full[t], 4:44])
                assert y[full[k], 1] == y[full[t], 1]
        # Solo el índice de la vista limpia positiva apunta al octeto.
        out[ids[0]] = full
    return out


def make():
    previous = BUILD / "ciclos300/nube/banco300.npz"
    assert sha(previous) == OLD
    target = BUILD / "ciclos306/nube/banco306.npz"
    data = {}
    used = set()
    report = dict(
        previous=OLD,
        source=sha(Path(__file__)),
        cohorts={},
        hashes={},
        shapes={},
        labels={},
    )
    with np.load(previous, allow_pickle=False) as src:
        for group, parts in (("entrena", (125, 131, 137)), ("verifica", (143,))):
            x = src[group + "_x"]
            y = src[group + "_label"][:, :44]
            n = 0
            arrays = []
            for k in parts:
                with np.load(BUILD / f"ciclos186/z{k}.npz", allow_pickle=False) as raw:
                    key, seed = raw["keys"], raw["seed"]
                    assert not used.intersection(seed)
                    used.update(seed)
                    np.testing.assert_array_equal(x[n : n + len(key)], raw["x"])
                plan = json.loads(
                    (BUILD / f"ciclos{k - 5}/estres/reto.json").read_text()
                )
                mapped = align(y, key, seed, plan, n)
                count = int((mapped[:, 0] >= 0).sum())
                report["cohorts"][k] = dict(rows=len(key), complete=count)
                arrays.append(mapped)
                n += len(key)
            assert n == len(x)
            octets = np.concatenate(arrays)
            num = int((octets[:, 0] >= 0).sum())
            report["labels"][group] = dict(
                rows=n, events=int(y[:, 0].sum()), octets=num, pairs=4 * num
            )
            data[group + "_x"] = x
            data[group + "_label"] = np.column_stack([y, octets])
    for k, v in data.items():
        assert v.dtype == np.float32 and np.isfinite(v).all()
        report["hashes"][k] = hashlib.sha256(v.tobytes()).hexdigest()
        report["shapes"][k] = v.shape
    with target.open("xb") as f:
        np.savez_compressed(f, **data)
    report["input"] = sha(target)
    (HERE / "matrices.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["labels"], report["input"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren las comprobaciones")
    make()
