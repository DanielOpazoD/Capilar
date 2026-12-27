"""Congelar exactamente las matrices sintéticas del factorial anterior."""

import json
import shutil
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Z = HERE.parents[1] / "build/ciclos420"
Y = Z.parent / "ciclos414"
V = Z.parent / "ciclos402"


def export():
    source = Y / "nube/banco414.npz"
    prev = json.loads((HERE.parent / "Ciclos414/nube/matrices.json").read_text())
    assert sha256(source.read_bytes()).hexdigest() == prev["input"]
    with np.load(source, allow_pickle=False) as data:
        assert {k: sha256(data[k].tobytes()).hexdigest() for k in data} == prev[
            "hashes"
        ]
        y = data["entrena_label"]
        assert y.shape == (8474, 44)
        assert (y[:, -2] == 0).sum() == 381 and (y[:, 41] >= 0).sum() == 572
        print(len(y), int((y[:, -1] >= 0).sum() // 2))
    shutil.copyfile(source, Z / "nube/banco420.npz")
    d = {k: prev[k] for k in ("input", "n", "v", "hashes")}
    d.update(
        source=sha256(Path(__file__).read_bytes()).hexdigest(),
        modules={"../Ciclos414/datos414.py": prev["source"]},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(d, indent=2) + "\n")


if __name__ == "__main__":
    export()
