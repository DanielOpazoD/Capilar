"""Datos numéricos de entrenamiento. Se excluyen examen, calibración y material personal."""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
ORIGINAL = BUILD / "ciclos312/nube/banco312.npz"
GEM = BUILD / "ciclos318/gemelos"
PREV = HERE.parents[1] / "Ciclos312/nube/matrices.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make():
    prior = json.loads(PREV.read_text())
    assert (
        sha(ORIGINAL)
        == prior["input"]
        == "a97d9b9892d1a307c9deeeba3a2a05e92bcfc70824bc1da79a9f299c4b682def"
    )
    with np.load(ORIGINAL, allow_pickle=False) as original:
        outputs = dict(original)
    meta = {
        "previous": sha(ORIGINAL),
        "source": sha(Path(__file__)),
        "cohorts": prior["cohorts"],
        "twins": {},
        "excluded": [],
        "hashes": {},
        "shapes": {},
    }
    for k, interval in (
        ("entrena", range(27000001, 27000073)),
        ("verifica", range(27000073, 27000097)),
    ):
        x = []
        dates = []
        for s in interval:
            with (
                np.load(GEM / f"{s}.npz", allow_pickle=False) as a,
                np.load(
                    GEM.parent / "compresion" / f"{s}.npz", allow_pickle=False
                ) as b,
            ):
                assert int(a["seed"]) == s
                if a["x"].size == 0 or b["x"].size == 0:
                    meta["excluded"].append(s)
                    continue
                assert a["x"].shape == b["x"].shape == (4, 38, 92)
                assert 5.49 <= a["t"][0] < a["t"][1] <= 8.61
                assert 0.64 <= np.diff(a["t"])[0] <= 1.86
                x.append(np.concatenate([a["x"], b["x"]], axis=2))
                dates.append(a["t"])
        assert len(x) >= len(interval) // 2
        outputs[k + "_twin"] = np.stack(x)
        outputs[k + "_dates"] = np.stack(dates)
        meta["twins"][k] = len(x)
    for label, v in outputs.items():
        assert np.isfinite(v).all() and v.dtype == np.float32
        meta["hashes"][label] = hashlib.sha256(v.tobytes()).hexdigest()
        meta["shapes"][label] = v.shape
    dst = BUILD / "ciclos318/nube/banco318.npz"
    with dst.open("xb") as f:
        np.savez_compressed(f, **outputs)
    meta["input"] = sha(dst)
    (HERE / "matrices.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(meta["twins"], meta["excluded"], meta["input"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    make()
