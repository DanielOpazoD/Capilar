"""Archivo local sin pérdida. Una referencia por mano y diferencias exactas de cada película."""

import csv
import json
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

import numpy as np

from rgb319 import DEST, ROOT, TABLE

PACK = DEST / "sinperdida"


def pack(job):
    seed, group = job
    paths = [DEST / (key + ".rgb") for key in group]
    dst = PACK / f"{seed}.zst"
    if not dst.exists():
        matrix = np.stack([np.fromfile(p, dtype="u1") for p in paths])
        matrix[1:] -= matrix[:1]
        part = dst.with_suffix(".part")
        with part.open("wb") as f:
            subprocess.run(
                ["zstd", "-q", "-2", "-c"],
                input=memoryview(matrix).cast("B"),
                stdout=f,
                check=True,
            )
        part.replace(dst)
    data = subprocess.check_output(["zstd", "-dq", "-c", str(dst)])
    matrix = np.frombuffer(data, dtype="u1").copy().reshape(len(paths), -1)
    matrix[1:] += matrix[:1]
    for key, decoded, path in zip(group, matrix, paths, strict=True):
        assert sha256(decoded).hexdigest() == group[key]
        if path.exists():
            assert sha256(path.read_bytes()).hexdigest() == group[key]
        elif "--restaurar" in sys.argv:
            path.write_bytes(decoded)
    return {
        "seed": seed,
        "keys": list(group),
        "bytes": matrix.size,
        "packed": dst.stat().st_size,
        "sha": sha256(dst.read_bytes()).hexdigest(),
    }


def main():
    assert __debug__
    data = defaultdict(dict)
    with TABLE.open() as f:
        for row in csv.DictReader(f):
            for k in ["event", "control"]:
                data[row["seed"]][row[k]] = row["raw" + k.title()]
    assert len(data) == 98 and sum(map(len, data.values())) == 388
    PACK.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        groups = list(pool.map(pack, data.items()))
    print(sum(d["bytes"] for d in groups), sum(d["packed"] for d in groups))
    (PACK / "manifiesto.json").write_text(json.dumps(groups, indent=2) + "\n")
    print(ROOT.name, "verificado")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    main()
