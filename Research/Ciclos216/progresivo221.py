"""Lectura por prefijos. Contraste adverso por sustitución de la zona de medida."""

import torch
import numpy as np
from prefijos219 import folders
from cierres219 import pad, run
from rutas216 import T, ROOT, read, write
from sello220 import verify


def assess(rows):
    features = []
    times = []
    n = []
    ids = []
    result = []
    for i, r in enumerate(rows):
        d = {k: r[k] for k in ("key", "seed", "start", "T", "slot")}
        with np.load(T / "registro" / (r["key"] + ".npz")) as f:
            assert r["sha"] == f["sha"].item()
            d.update(
                n=int(f["n"]),
                reason=str(f["reason"].item()),
                checks=f["checks"].tolist(),
            )
            if d["n"]:
                n.append(d["n"])
                ids.append(i)
                features.append(pad(f["raw"]))
                times.append(float(f["start"]))
            else:
                d.update({"211": None, "219": None})
        result.append(d)
    if not ids:
        return result
    a = np.stack(features)
    out = run(a, times, n)
    for j, i in enumerate(ids):
        result[i].update(out[j])
    for k, idx in enumerate([np.arange(127) % 8 + 127, np.arange(127) % 15 + 135]):
        copy = a.copy()
        copy[:, :, :127] = a[:, :, idx]
        alt = run(copy, times, n)
        for j, i in enumerate(ids):
            result[i][f"ref{k}"] = alt[j]["219"]
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    verify()
    rows = [r for f in folders() for r in read(f)]
    assert len(rows) == 768
    results = []
    for j in range(0, len(rows), 48):
        results.extend(assess(rows[j : j + 48]))
    verify()
    path = ROOT / "Prefijos.json"
    assert not path.exists()
    write(path, results)
