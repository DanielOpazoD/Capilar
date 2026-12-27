"""Comparación con 489 sobre las mismas manos históricas. La validación 490 se reserva."""

import hashlib
import json
import shutil

import numpy as np
from rutas496 import HERE, WORK, HISTORY


def export():
    source = HISTORY / "nube/banco489.npz"
    card = json.loads((HERE.parent / "Ciclos486/nube/matrices.json").read_text())
    assert card["input"] == hashlib.sha256(source.read_bytes()).hexdigest()
    target = WORK / "nube/banco494.npz"
    target.parent.mkdir(exist_ok=True, parents=True)
    groups = card["seeds"]
    assert not set(groups["entrena"]) & set(groups["verifica"])
    assert max(sum(groups.values(), [])) < 31041001
    counts = {}
    with np.load(source, allow_pickle=False) as data:
        for k, expected in (("entrena", 387), ("verifica", 85)):
            assert len(groups[k]) == len(set(groups[k])) == expected
            y = data[k + "_label"].reshape(expected, 9, 42)
            x = data[k + "_x"]
            assert x.shape == (9 * expected, 19, 372)
            assert np.all(y[:, :, 3] == y[:, :1, 3])
            assert np.all(y[:, :3, 0] > 0) and np.all(y[:, 3:, 0] == 0)
            assert np.all(y[:, 3:6, 1] == 1) and np.all(y[:, 6:, 1] == 0)
            counts[k] = np.histogram(y[:, 0, 0], [0.0, 6.0, 7.5, 8.0, 8.50001, 11.0])[
                0
            ].tolist()
            for key in (k + "_label", k + "_x"):
                assert (
                    hashlib.sha256(data[key].tobytes()).hexdigest()
                    == card["hashes"][key]
                )
    if not target.exists():
        shutil.copyfile(source, target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == card["input"]
    card["ranges"] = counts
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(counts)


if __name__ == "__main__":
    export()
