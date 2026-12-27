"""Añadir pares CRF de 406 y 412 al entrenamiento, sin usar manos de 418 a 430."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZZ = HERE.parents[1] / "build/ciclos426"
Z = ZZ.parent / "ciclos420"
V = ZZ.parent / "ciclos402"


def paired():
    screen = np.load(Z / "screen.npy", mmap_mode="r")
    old = list(map(json.loads, (Z / "screen.jsonl").open()))
    features = []
    labels = []
    for b, d in enumerate((406, 412), 1):
        base = HERE.parent / f"Ciclos{d - 4}"
        curves = json.loads((base / f"Curvas{d}.json").read_text())
        with (base / f"Evaluacion{d}.csv").open() as f:
            rows = list(csv.DictReader(f))
        scenes = {}
        for j, r in enumerate(rows):
            assert int(r["valid"])
            t, m, _, seed = old[960 * b + j][:4]
            assert int(r["seed"]) == seed and float(r["T"] or 0) == (t or 0)
            if r["case"] == "nula":
                continue
            key = tuple(r[k] for k in ("seed", "family", "light", "motion"))
            pair = scenes.setdefault(key, {})
            cond = (r["case"], r["crf"])
            assert cond not in pair
            pair[cond] = (j, r)
        for pair in scenes.values():
            assert len(pair) == 4
            for typ in ["llega", "detenida"]:
                for code in ["18", "28"]:
                    j, r = pair[typ, code]
                    features.append(screen[960 * b + j])
                    labels.append(
                        [
                            float(r["T"] or 0),
                            float(typ == "detenida"),
                            float(r["family"] == "doble"),
                            *curves[r["key"]]["target"],
                        ]
                    )
    return np.array(features, dtype="f"), np.array(labels, dtype="f")


def export():
    p = Z / "nube/banco420.npz"
    orig = json.loads((HERE.parent / "Ciclos420/nube/matrices.json").read_text())
    assert sha256(p.read_bytes()).hexdigest() == orig["input"]
    data = dict(np.load(p, allow_pickle=False))
    x, y = paired()
    assert y.shape == (1536, 41) and np.array_equal(y[::2], y[1::2])
    for k in ("entrena_label", "verifica_label"):
        data[k] = np.insert(data[k], 41, -1, axis=1)
    n = len(data["entrena_label"])
    ix = np.arange(len(y)) + n
    added = np.column_stack([y, ix ^ 1, np.full((len(y), 2), -1), ix ^ 2]).astype("f")
    assert n % 4 == 2 and len(y) % 4 == 0
    added[:, -1] = n + (np.arange(len(y)) ^ 2)
    data["entrena_label"] = np.concatenate([data["entrena_label"], added])
    data["entrena_x"] = np.concatenate([data["entrena_x"], x])
    assert all(np.isfinite(t).all() and t.dtype == "float32" for t in data.values())
    f = ZZ / "nube/banco426.npz"
    np.savez_compressed(f, **data)
    card = dict(
        source=sha256(Path(__file__).read_bytes()).hexdigest(),
        modules={"../Ciclos420/datos420.py": orig["source"]},
        input=sha256(f.read_bytes()).hexdigest(),
        hashes={k: sha256(t.tobytes()).hexdigest() for k, t in data.items()},
        historical=orig["input"],
        n=n + len(y),
        v=len(data["verifica_x"]),
        compressionPairs=len(y) // 2,
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
