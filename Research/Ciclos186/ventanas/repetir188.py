"""Reproducir tres tomas desde MP4 sin usar la caché de ventanas intermedias."""

import hashlib, json, sys
import numpy as np
from extraer188 import CACHE, jobs, intermedio


def repeat(k):
    tasks = list(jobs(k))
    with np.load(CACHE / f"{k}.npz") as f:
        keys = f["keys"].tolist()
        x = f["x"]
    assert len(tasks) == len(x) == len(keys)
    m = []
    for i in (0, len(tasks) // 2, len(tasks) - 1):
        folder, path = tasks[i]
        assert path.stem == keys[i]
        with np.load(folder / "raw" / (path.stem + ".npz")) as f:
            assert f["digest"].item() == hashlib.sha256(path.read_bytes()).hexdigest()
            y, t = intermedio(path, f["x"])
            assert abs(t - f["start"].item()) < 1e-6
        np.testing.assert_allclose(x[i], y, rtol=0, atol=1e-6)
        m.append(dict(key=keys[i], maxDiff=float(np.max(np.abs(x[i] - y)))))
    return m


if __name__ == "__main__":
    for k in map(int, sys.argv[1:]):
        reports = repeat(k)
        print(json.dumps(reports, indent=2))
