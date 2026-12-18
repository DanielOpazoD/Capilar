"""Punto de entrada en una máquina Spot A2 de 8 GPU. Aislar cada lector en una GPU."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    from google.cloud import storage

    bucket = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(
        os.environ["PILOTO_SALIDA"]
    )
    inputs = json.loads(os.environ["HUELLAS"])
    assert set(inputs) == {"banco73.npz", "entrenar73.py", "red73.py"}
    start = int(os.environ["PRIMERA"])
    count = int(os.environ["CANTIDAD"])
    assert 9 <= start < 33 and 1 <= count <= 8 and start + count <= 33
    devices = os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",")
    if devices == [""]:
        devices = list(map(str, range(count)))
    assert len(set(devices)) == len(devices) == count
    with tempfile.TemporaryDirectory(dir="/tmp") as folder:
        base = Path(folder)
        for name, expected in inputs.items():
            path = base / name
            bucket.blob("programa/" + name).download_to_filename(str(path), timeout=85)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
        processes = []
        for i, device in enumerate(devices):
            env = dict(
                os.environ, RED=str(start + i), CUDA_VISIBLE_DEVICES=device, HOME=folder
            )
            processes.append(
                subprocess.Popen(
                    [sys.executable, "-Bu", str(base / "entrenar73.py")],
                    cwd=base,
                    env=env,
                )
            )
        codes = [p.wait() for p in processes]
        if any(codes):
            raise RuntimeError(codes)


if __name__ == "__main__":
    main()
