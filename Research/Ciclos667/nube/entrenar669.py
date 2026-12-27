"""Una red por GPU. Sin subir archivos de pacientes ni grabaciones reales."""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sim669.zip"))
import numpy as np
from factorial667 import render
from red669 import Clock, maps, objective
import torch


def train(index, steps=12000, families=24576, batch=128, device="cuda", limit=640):
    t0 = time.monotonic()
    use_cuda = device == "cuda"
    seed = 15000000 + index // 2 * 100000
    torch.manual_seed(seed)
    if use_cuda:
        torch.set_float32_matmul_precision("high")
    block = min(128, families)
    assert families % block == 0 and batch % 8 == 0
    cache = []
    for first in range(0, families, block):
        z, q, pos, t, y = render(block, seed + first, device)
        xs = [maps(z, q, pos).half(), t, y]
        if not cache:
            cache = [
                torch.empty((families, 8, *v.shape[1:]), dtype=v.dtype, device=device)
                for v in xs
            ]
        for dest, v in zip(cache, xs):
            dest[first : first + block] = v.unflatten(0, (-1, 8))
    setup = time.monotonic() - t0
    physical = bool(index % 2)
    net = Clock(physical).to(device)
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=0.0012, weight_decay=0.012, fused=use_cuda
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0012, total_steps=steps, pct_start=0.09
    )
    grid = torch.arange(1, 101, device=device) / 10
    history = []
    for i in range(steps):
        ids = torch.randint(families, (batch // 8,), device=device)
        x, t, y = [v.index_select(0, ids).flatten(0, 1).float() for v in cache]
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_cuda, dtype=torch.bfloat16):
            out = net(x)
        loss = objective(out, t, y, grid)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2)
        optimizer.step()
        schedule.step()
        if i % 250 == 0 or i + 1 == steps:
            value = loss.item()
            if not np.isfinite(value):
                raise ValueError("Pérdida no finita")
            history.append([i + 1, value])
            print(index, i + 1, value, flush=True)
            if time.monotonic() - t0 > limit:
                break
    state = {k: a.detach().cpu().numpy() for k, a in net.state_dict().items()}
    return state, dict(
        index=index,
        steps=i + 1,
        batch=batch,
        families=families,
        seed=seed,
        physical=physical,
        history=history,
        setup=setup,
    )


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    from google.cloud import storage

    t = time.time()
    group = int(os.environ["GRUPO"])
    worker = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    index = 2 * group + worker
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(
        os.environ["PILOTO_SALIDA"]
    )
    sources = dict(
        zip(
            ("program", "model", "input"),
            [sha(ROOT / f) for f in ("entrenar669.py", "red669.py", "sim669.zip")],
        )
    )
    state, card = train(index)
    import torch

    torch.cuda.synchronize()
    p = Path("/tmp") / f"color{index}.npz"
    np.savez_compressed(p, **state)
    card.update(
        **sources,
        group=group,
        worker=worker,
        begin=t,
        end=time.time(),
        gpu=torch.cuda.get_device_name(0),
        torch=str(torch.__version__),
        numpy=np.__version__,
        cuda=torch.version.cuda,
        peakBytes=torch.cuda.max_memory_allocated(),
        sha256=sha(p),
    )
    j = p.with_suffix(".json")
    j.write_text(json.dumps(card, allow_nan=False))
    for file in (p, j):
        store.blob("resultado/" + file.name).upload_from_filename(
            str(file), if_generation_match=0, timeout=120
        )


if __name__ == "__main__":
    main()
