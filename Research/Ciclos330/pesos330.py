"""Incorporar solamente pesos y fichas de las ocho réplicas verificadas."""

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos330/nube"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export():
    target = ROOT / "nube/pesos"
    target.mkdir(exist_ok=True)
    for i in range(8):
        src = BUILD / f"gpu/color{i}.npz"
        meta = src.with_suffix(".json")
        m = json.loads(meta.read_text())
        if not all(
            [
                m["index"] == i,
                m["family"] == i // 2,
                m["train"] == 10473,
                m["validation"] == 2683,
                m["input"]
                == json.loads((ROOT / "nube/matrices.json").read_text())["input"],
                m["model"] == digest(ROOT / "train330.py"),
                m["program"] == digest(ROOT / "nube/entrenar330.py"),
                m["sha256"] == digest(src),
                "L4" in m["gpu"],
                m["selected"] <= m["steps"],
            ]
        ):
            raise ValueError(f"Discrepancia de entrenamiento en {i}")
        with np.load(src, allow_pickle=False) as state:
            if not all(np.isfinite(state[k]).all() for k in state.files):
                raise ValueError("Pesos no finitos")
        for path in (src, meta):
            output = target / path.name
            if output.exists() and digest(output) != digest(path):
                raise FileExistsError(output)
            if not output.exists():
                shutil.copyfile(path, output)
        print(i, m["gpu"], m["selected"], m["steps"])


if __name__ == "__main__":
    export()
