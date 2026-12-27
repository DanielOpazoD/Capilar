"""Reproducir las matrices de déficit canónico y emparejar vistas sintéticas de la misma mano."""

import argparse, hashlib, json
from pathlib import Path
import numpy as np


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make(root, out):
    original = root / "ciclos264/nube/banco265.npz"
    previous = sha(original)
    assert (
        previous == "7372b402c1317f3dfbe1ad58299b88b830a1f5dae53d24203c1c437a3db76d99"
    )
    report = dict(
        previous=previous,
        n=5709,
        v=1915,
        cohorts={},
        shapes={},
        hashes={},
        labels={},
        source=sha(Path(__file__)),
    )
    seeds = set()
    arrays = {}
    with np.load(original, allow_pickle=False) as source:
        for group, parts in (("entrena", (125, 131, 137)), ("verifica", (143,))):
            x = source[group + "_x"]
            y = source[group + "_label"]
            before = y[:, 6:44].copy()
            other = np.full(len(y), -1, np.float32)
            offset = 0
            used = []
            for k in parts:
                fields = root / "ciclos186" / f"z{k}.npz"
                cells = root / "ciclos180" / f"celdas{k}.npz"
                with (
                    np.load(fields, allow_pickle=False) as raw,
                    np.load(cells, allow_pickle=False) as atlas,
                ):
                    keys = atlas["keys"]
                    np.testing.assert_array_equal(keys, raw["keys"])
                    n = len(keys)
                    np.testing.assert_array_equal(x[offset : offset + n], raw["x"])
                    np.testing.assert_array_equal(
                        y[offset : offset + n, :2], raw["y"][:, :2]
                    )
                    j = raw["y"][:, 2]
                    np.testing.assert_array_equal(
                        y[offset : offset + n, 2], np.where(j >= 0, j + offset, -1)
                    )
                    assert not set(raw["seed"]) & seeds
                    used.extend(raw["seed"])
                    seeds.update(raw["seed"])
                lookup = {}
                folder = root / f"ciclos{k - 5}"
                for name in (str(k), "deriva", "estres"):
                    with np.load(
                        folder / "luz" / f"{name}.npz", allow_pickle=False
                    ) as f:
                        lookup.update(zip(f["keys"], f["canonical"]))
                canonical = np.stack([lookup[key] for key in keys])
                assert canonical.shape == (n, 38) and np.isfinite(canonical).all()
                y[offset : offset + n, 6:44] = canonical
                # Se exige disponer de las ocho tomas y de la misma respuesta simulada.
                indices = {key: offset + i for i, key in enumerate(keys)}
                plans = json.loads((folder / "estres/reto.json").read_text())
                complete = 0
                for start in range(0, len(plans), 8):
                    cells = plans[start : start + 8]
                    assert [r["arm90"] for r in cells] == [
                        v
                        for v in ("limpio", "luz", "movimiento", "ambos")
                        for _ in range(2)
                    ]
                    assert len({r["seed"] for r in cells}) == 1
                    ids = [indices.get(r["key"], -1) for r in cells]
                    if min(ids) < 0:
                        continue
                    assert all(used[i] == r["seed"] for i, r in zip(ids, cells))
                    assert np.array_equal(y[ids[::2], 2], ids[1::2])
                    for j, i in enumerate(ids):
                        twin = ids[j ^ 6]
                        np.testing.assert_array_equal(y[i, :2], y[twin, :2])
                        np.testing.assert_array_equal(y[i, 4:], y[twin, 4:])
                        assert other[i] < 0 and y[i, 5] == 1
                        other[i] = twin
                    complete += 1
                report["cohorts"][k] = dict(rows=n, complete=complete)
                offset += n
            assert offset == len(x) == len(y) and not y[:, 3].any()
            mate = np.flatnonzero(other >= 0)
            np.testing.assert_array_equal(other[other[mate].astype(int)], mate)
            assert np.all((y[:, 0] == 0) | (y[:, 4] == 0))
            assert not y[y[:, 5] == 0, 6:].any()
            changed = np.max(abs(before - y[:, 6:44]), axis=1)
            report["labels"][group] = dict(
                hands=len(set(used)),
                events=int(y[:, 0].sum()),
                pairs=int((y[:, 2] >= 0).sum()),
                halt=int(y[:, 4].sum()),
                available=int(y[:, 5].sum()),
                different=int((changed > 0).sum()),
                maximum=float(changed.max()),
                twins=len(mate) // 2,
            )
            arrays[group + "_x"] = x
            arrays[group + "_label"] = np.column_stack([y, other])
    for field, raw in arrays.items():
        assert raw.dtype == np.float32 and np.isfinite(raw).all()
        report["hashes"][field] = hashlib.sha256(raw.tobytes()).hexdigest()
        report["shapes"][field] = list(raw.shape)
    with out.open("xb") as f:
        np.savez_compressed(f, **arrays)
    report["input"] = sha(out)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--destino", type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(make(args.build, args.destino), indent=2, allow_nan=False))
