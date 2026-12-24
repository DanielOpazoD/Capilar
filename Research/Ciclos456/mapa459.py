"""Extracción ciega por clave, sin cargar el manifiesto de desenlaces."""

from pathlib import Path
import json, sys
import numpy as np
import cv2 as cv
from hashlib import sha256
from rastreo459 import predict

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos456"


def compute(root, key):
    path = root / "clips" / (key + ".mp4")
    cache = root / "fotos" / (key + ".npz")
    sig = sha256(path.read_bytes()).hexdigest()
    record = json.loads(cache.with_suffix(".json").read_text())
    assert record["sha"] == sig
    if "reject" in record:
        return predict(path, record)
    with np.load(cache, allow_pickle=False) as f:
        assert f["sha"].item() == sig
        return predict(path, f)


def run(tag):
    import banco460

    if tag not in banco460.GROUPS:
        raise ValueError(tag)
    root = banco460.ROOT
    # Solo columnas de claves para localizar sus ficheros.
    keys = [
        r["key"]
        for seed in banco460.GROUPS[tag]
        for r in json.loads((root / "meta" / f"{seed}.json").read_text())
    ]
    assert len(set(keys)) == len(keys) == len(banco460.GROUPS[tag]) * 9
    out = {key: compute(root, key) for key in keys}
    dst = WORK / f"rastreo460{tag}.json"
    temp = dst.with_suffix(".tmp")
    temp.write_text(json.dumps(out, allow_nan=False))
    temp.replace(dst)
    print(tag, len(out), flush=True)


if __name__ == "__main__":
    cv.setNumThreads(1)
    for arg in sys.argv[1:]:
        run(arg)
