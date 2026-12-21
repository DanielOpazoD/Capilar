"""Procesar por cierres una de cada tres manos y la frontera nativa completa."""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import time, hashlib, json
import numpy as np
from causal198 import obtener

HOME = Path(__file__).resolve().parents[2] / "build/ciclos210"
OUT = HOME / "registro"


def folders():
    for where, start, n in [
        ("banco/173/prueba", 11300001, 48),
        ("banco/173/testigo", 11300101, 48),
        ("banco/deriva/reto", 11400001, 48),
        ("banco/estres/reto", 11500001, 96),
        ("frontera/reto", 11600001, 64),
    ]:
        for k in range(0, n, 1 if n == 64 else 3):
            yield HOME / where / f"{start + k}.json"


def read(job):
    folder, key, digest = job
    path = folder / "clips" / (key + ".mp4")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    dst = OUT / (key + ".npz")
    if dst.is_file():
        with np.load(dst) as a:
            assert a["sha"].item() == digest
        return
    raw, start = obtener(path)
    tmp = dst.with_suffix(".partial.npz")
    if raw is None:
        np.savez(tmp, sha=digest, ok=False)
    else:
        np.savez(tmp, raw=raw, start=float(start), sha=digest, ok=True)
    tmp.replace(dst)


def main():
    OUT.mkdir(exist_ok=True)
    pending = set(folders())
    keys = set()
    start = time.monotonic()
    with ProcessPoolExecutor(2) as pool:
        while pending:
            jobs = []
            for f in sorted(pending):
                if not f.is_file():
                    continue
                rows = json.loads(f.read_text())
                jobs.extend((f.parent, r["key"], r["sha"]) for r in rows)
                pending.remove(f)
            assert time.monotonic() - start < 5000
            if not jobs:
                time.sleep(4)
                continue
            for item, _ in zip(jobs, pool.map(read, jobs), strict=True):
                assert item[1] not in keys
                keys.add(item[1])
                if len(keys) % 32 == 0:
                    print(len(keys), round(time.monotonic() - start, 1), flush=True)
    assert len(keys) == 896


if __name__ == "__main__":
    main()
