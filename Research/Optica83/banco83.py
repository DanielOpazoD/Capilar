"""Las etiquetas latentes nunca forman parte de las entradas de inferencia."""

import json
from pathlib import Path
import numpy as np
from banco81 import compact

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/r83"
OLD = HOME.parent / "r82"


def fresh():
    with np.load(HOME / "latente.npz", allow_pickle=False) as f:
        curves = dict(zip(f["keys"].astype(str), f["d"], strict=True))
    result = {g: [] for g in ["entrena", "verifica"]}
    for g in ["ajuste", "prueba"]:
        rows = json.loads((OLD / (g + ".json")).read_text())
        for j, r in enumerate(rows):
            i = r["index82"]
            assert i == j % 10 and r["key"] in curves
            with np.load(OLD / "raw" / (r["key"] + ".npz")) as f:
                assert f["digest"].item() == r["sha"]
                valid = f["x"].size > 0
                x = compact(f["x"]) if valid else np.zeros((39, 15, 4), "e")
                t = r["T"] + r["start"] - float(f["start"]) if valid and r["T"] else 0.0
            y = np.array([valid, r["T"] is not None, t, *curves.pop(r["key"])], "f")
            group = "verifica" if g == "prueba" and r["seed"] % 2 == 0 else "entrena"
            result[group].append((x, y))
    assert not curves
    return result


def make():
    out = {}
    extra = fresh()
    with np.load(OLD / "banco82.npz") as f:
        for g, n in [("entrena", 7200), ("verifica", 1000)]:
            x, y = map(np.stack, zip(*extra[g]))
            old = f[g + "_label"][:n]
            a = np.concatenate([f[g + "_x"][:n], x])
            b = np.concatenate([np.pad(old, ((0, 0), (0, 38)), constant_values=-9), y])
            assert np.isfinite(a).all() and np.isfinite(b).all()
            assert np.all(b[n:, 1].reshape(-1, 10) == [1, 0, 1, 0, 0, 0, 1, 1, 0, 0])
            out[g + "_x"] = a
            out[g + "_label"] = b
            print(g, a.shape, a.dtype, b.shape, b.dtype, int(b[:, 0].sum()))
    np.savez_compressed(HOME / "temp83.npz", **out)
    (HOME / "temp83.npz").replace(HOME / "banco83.npz")


if __name__ == "__main__":
    make()
