"""Diagnóstico de desarrollo exclusivamente en la campaña 149."""

import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from extraer188 import intermedio, jobs, CACHE


def run(task):
    folder, path = task
    with np.load(folder / "raw" / (path.stem + ".npz")) as f:
        assert f["digest"].item() == hashlib.sha256(path.read_bytes()).hexdigest()
        z, start = intermedio(path, f["x"], posterior=True)
        assert abs(start - f["start"].item()) < 1e-6 and np.isfinite(z).all()
    return z


if __name__ == "__main__":
    tasks = list(jobs(149))
    CACHE.mkdir(parents=True, exist_ok=True)
    final = CACHE / "149interpolado.npz"
    if final.exists():
        raise FileExistsError("Ya existe el control 149")
    with ProcessPoolExecutor(int(os.getenv("WORKERS", 4))) as pool:
        data = np.stack(list(pool.map(run, tasks, chunksize=2)))
        np.savez(final, x=data, keys=[path.stem for _, path in tasks])
