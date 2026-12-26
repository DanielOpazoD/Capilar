"""Una tarea por GPU. Los datos se simulan en la tarea, nunca se suben grabaciones."""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sim615.zip"))
import numpy as np
from muestras609 import make


def train(index, steps=10200, families=6144, batch=128, device="cuda", limit=650):
    t0 = time.monotonic()
    start = 6700000 + max(0, index - 1) * 7000
    seed = 90315 + max(0, index - 1)
    data = make(start, families, 3 if device == "cuda" else 0)
    import torch
    from torch.nn import functional as F

    from geometria614 import describe
    from red615 import Clock

    torch.set_num_threads(2)
    torch.manual_seed(seed)
    use_cuda = device == "cuda"
    if use_cuda:
        assert torch.cuda.is_available()
    # Precalcular en float32. La geometría depende solo de las señales de la cámara.
    z, q, pos, y, path, label = data
    del data
    chunk = 64
    features = []
    for i in range(0, families, chunk):
        obs = [
            torch.as_tensor(a[i : i + chunk], device=device).flatten(0, 1)
            for a in (z, q, pos)
        ]
        features.append(describe(*obs).reshape(-1, 8, 101, 96))
    x = torch.cat(features, dim=0)
    del features, z, q, pos, obs
    tensors = [x] + [
        torch.as_tensor(u, device=device)
        for u in (y[:, :, :, :, 0].mean(-1), path, label)
    ]
    del y, path, label
    if use_cuda:
        torch.set_float32_matmul_precision("high")
    net = Clock(spatial=index != 0).to(device)
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=0.0017, weight_decay=0.012, fused=use_cuda
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0017, total_steps=steps, pct_start=0.07
    )
    assert batch % 8 == 0
    width = [0.098, 0.098, 0.068, 0.14][index]
    rank = [0.22, 0.22, 0.55, 0.12][index]
    elapsed = time.monotonic() - t0
    records = []
    print("Preparación", index, elapsed, flush=True)
    for i in range(steps):
        ids = torch.randint(families, (batch // 8,), device=device)
        f, c, p, k = [a.index_select(0, ids).flatten(0, 1) for a in tensors]
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_cuda, dtype=torch.bfloat16):
            logit, density, t, phase, color = net(f)
        target = k[::8, 3]
        label = torch.cat(
            (k[:, :3], (p[:, 80:81] < 0.9).float() * (p[:, 100:101] >= 0.9).float()), 1
        )
        cls = F.binary_cross_entropy_with_logits(logit, label, reduction="none")
        cls = (
            cls[:, 0].mean()
            + 0.4 * cls[:, 1].mean()
            + 0.65 * cls[:, 2].mean()
            + 0.25 * cls[:, 3].mean()
        )
        # Condicionar el reloj a una llegada. Los negativos enseñan la abstención.
        reference = (-0.5 * ((net.grid - target[:, None]) / width) ** 2).softmax(1)
        ce = -(density[::8].log_softmax(1) * reference).sum(1).mean()
        timing = F.smooth_l1_loss(t[::8], target, beta=0.07)
        curve = (
            F.smooth_l1_loss(phase, p, beta=0.015, reduction="none") * k[:, 1:2]
        ).mean() * 2
        clean = F.smooth_l1_loss(color, c, beta=0.025)
        order = F.softplus(0.8 - logit[::8, 0] + logit[6::8, 0]).mean()
        loss = (
            cls
            + rank * order
            + (0.15 if index != 3 else 0.24) * ce
            + 0.85 * timing
            + 3 * curve
            + 1.5 * clean
        )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        optimizer.step()
        schedule.step()
        if i % 500 == 0 or i + 1 == steps:
            values = [
                float(v.detach()) for v in [loss, cls, ce, timing, curve, clean, order]
            ]
            assert np.isfinite(values).all()
            records.append([i + 1, *values])
            print(index, i + 1, values, flush=True)
            if time.monotonic() - t0 > limit:
                break
    state = {key: a.detach().cpu().numpy() for key, a in net.state_dict().items()}
    return state, {
        "index": index,
        "steps": i + 1,
        "batch": batch,
        "families": families,
        "seed": seed,
        "first": start,
        "spatial": index != 0,
        "width": width,
        "rankingWeight": rank,
        "history": records,
        "setup": elapsed,
    }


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
            [sha(ROOT / f) for f in ("entrenar615.py", "red615.py", "sim615.zip")],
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
