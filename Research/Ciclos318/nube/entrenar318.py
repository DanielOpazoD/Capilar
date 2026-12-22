"""Cada tarea Cloud Run procesa dos inicializaciones y devuelve matrices NumPy."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from train318 import train


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco318.npz", allow_pickle=False) as f:
        for group in ["entrena", "verifica"]:
            data[group] = [
                torch.as_tensor(f[group + "_" + k], dtype=torch.float32, device=device)
                for k in ["x", "label", "twin", "dates"]
            ]
    return data


def assign(group, worker):
    assert group in range(2) and worker in range(2)
    i = 2 * group + worker
    return i, i + 4


def main():
    from google.cloud import storage

    start = time.monotonic()
    root = Path(__file__).resolve().parent
    assert torch.cuda.is_available()
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    group = int(os.environ["GRUPO"])
    worker = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(
        os.environ["PILOTO_SALIDA"]
    )
    sources = {
        k: sha(root / f)
        for k, f in [
            ("program", "entrenar318.py"),
            ("model", "train318.py"),
            ("input", "banco318.npz"),
        ]
    }
    assert (
        sources["input"]
        == "40b0ceee52286406dc3310d822e50dd5f9faff67b4e1a127430dde6cbcdf49ed"
    )
    data = prepare("cuda", root)
    for index in assign(group, worker):
        store.blob(f"resultado/listo{index}").upload_from_string(
            b"1", if_generation_match=0, timeout=12
        )
        first = time.time()
        state, card = train(index, data, "cuda", steps=2800, batch=128, limit=320.0)
        torch.cuda.synchronize()
        card.update(group=group, worker=worker, begin=first, end=time.time())
        out = Path("/tmp") / f"color{index}.npz"
        np.savez_compressed(out, **state)
        card.update(
            **sources,
            gpu=torch.cuda.get_device_name(0),
            torch=str(torch.__version__),
            cuda=torch.version.cuda,
            peakBytes=torch.cuda.max_memory_allocated(),
            sha256=sha(out),
            seconds=time.monotonic() - start,
        )
        report = out.with_suffix(".json")
        report.write_text(json.dumps(card, allow_nan=False))
        for p in (out, report):
            store.blob("resultado/" + p.name).upload_from_filename(
                str(p), if_generation_match=0, timeout=120
            )


if __name__ == "__main__":
    main()
