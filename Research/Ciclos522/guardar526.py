"""Archivado de la señal y del metadato de puntuación por separado."""

import json
import numpy as np
from rutas526 import HERE


INPUT = HERE / "Entradas526.npz"


def save():
    from banco526 import b
    from extraer526 import DEST

    fields = "key seed sha case crf T start family motion light glove neighbor contrast limit".split()
    meta = []
    features = []
    tensor = []
    for tag in ("examen", "replica", "extra"):
        for seed in b.GROUPS[tag]:
            for r in b.validate(seed):
                meta.append(dict(tag=tag, **{k: r[k] for k in fields}))
                with np.load(DEST / (r["key"] + ".npz"), allow_pickle=False) as archive:
                    assert archive["sha"].item() == r["sha"]
                    features.append(archive["features"].item())
                    x = archive["x"]
                    tensor.append(x if x.size else np.zeros((19, 372), dtype="f"))
                    assert bool(x.size) == ("reject" not in json.loads(features[-1]))
    assert len(meta) == len(tensor) == 648
    np.savez_compressed(
        INPUT,
        x=np.stack(tensor),
        meta=json.dumps(meta, allow_nan=False),
        features=json.dumps(features, ensure_ascii=False),
    )


if __name__ == "__main__":
    save()
