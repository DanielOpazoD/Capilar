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
sys.path.insert(0, str(ROOT / "sim624.zip"))
import numpy as np
from muestras609 import make


def train(index, steps=10600, families=6144, batch=128, device="cuda", limit=680):
    t0 = time.monotonic()
    start = 8000000 + max(0, index - 1) * 7000
    seed = 91624 + max(0, index - 1)
    z, q, pos, y, path, label = make(start, families, 3 if device == "cuda" else 0)
    import torch
    from torch.nn import functional as F

    from exposicion623 import pairs
    from red624 import Joint

    torch.set_num_threads(2)
    torch.manual_seed(seed)
    use_cuda = device == "cuda"
    if use_cuda:
        assert torch.cuda.is_available()
    x = torch.empty((families, 8, 2, 101, 99), device=device)
    target = torch.empty((families, 8, 2, 101, 3), device=device)
    for i in range(0, families, 32):
        sel = slice(i, i + 32)
        f, u = pairs(
            *[
                torch.as_tensor(a[sel], device=device).flatten(0, 1)
                for a in (z, q, pos, y)
            ]
        )
        x[sel] = f.reshape_as(x[sel])
        target[sel] = u.reshape_as(target[sel])
    del z, q, pos, y, f, u
    tensors = [
        x,
        target,
        torch.as_tensor(path, device=device),
        torch.as_tensor(label, device=device),
    ]
    if use_cuda:
        torch.set_float32_matmul_precision("high")
    net = Joint().to(device)
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=0.0014, weight_decay=0.015, fused=use_cuda
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0014, total_steps=steps, pct_start=0.08
    )
    assert batch % 16 == 0
    width = [0.10, 0.10, 0.071, 0.14][index]
    rank = [0.28, 0.28, 0.48, 0.16][index]
    elapsed = time.monotonic() - t0
    records = []
    print("Preparación", index, elapsed, flush=True)
    for i in range(steps):
        ids = torch.randint(families, (batch // 16,), device=device)
        f, c, p, k = [a.index_select(0, ids).flatten(0, 1) for a in tensors]
        f, c = f.flatten(0, 1), c.flatten(0, 1)
        p, k = [v.repeat_interleave(2, dim=0) for v in (p, k)]
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_cuda, dtype=torch.bfloat16):
            logit, density, t, phase, color = net(f)
        yes = t.reshape(-1, 8, 2)[:, 0].flatten()
        truth = k[:, 3].reshape(-1, 8, 2)[:, 0].flatten()
        late = ((p[:, 80] < 0.90) & (p[:, 100] >= 0.90)).float()
        labels = torch.cat(
            (
                k[:, :3],
                late[:, None],
                torch.arange(batch, device=device).remainder(2).float()[:, None],
            ),
            1,
        )
        cls = F.binary_cross_entropy_with_logits(logit, labels, reduction="none").mean(
            0
        )
        cls = (
            cls[0]
            + 0.35 * cls[1]
            + 0.60 * cls[2]
            + 0.26 * cls[3]
            + (0.1 if index else 0) * cls[4]
        )
        tmp = density.reshape(-1, 8, 2, 101)[:, 0].reshape(-1, 101)
        profile = (-0.5 * ((net.grid - truth[:, None]) / width) ** 2).softmax(1)
        ce = -(tmp.log_softmax(1) * profile).sum(1).mean()
        timing = F.smooth_l1_loss(yes, truth, beta=0.07)
        curve = (
            F.smooth_l1_loss(phase, p, beta=0.015, reduction="none") * k[:, 1:2]
        ).mean() * 2
        scores = logit[:, 0].reshape(-1, 8, 2)
        order = F.softplus(0.8 - scores[:, 0] + scores[:, 6]).mean()
        terms = F.smooth_l1_loss(color, c, beta=0.02, reduction="none").mean((0, 1))
        closure = F.smooth_l1_loss(color.sum(2), f[:, :, 96], beta=0.02)
        invariant = F.smooth_l1_loss(color[::2, :, :2], color[1::2, :, :2], beta=0.02)
        stable = F.smooth_l1_loss(yes[::2], yes[1::2], beta=0.08)
        separate = terms[0] + terms[1] + 2 * terms[2] + closure + 0.5 * invariant
        loss = (
            cls + rank * order + 0.16 * ce + 0.85 * timing + 3 * curve + 0.24 * stable
        )
        if index:
            loss = loss + 1.35 * separate
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2)
        optimizer.step()
        schedule.step()
        if i % 500 == 0 or i + 1 == steps:
            values = [
                float(v.detach())
                for v in [loss, cls, ce, timing, curve, order, *terms, closure, stable]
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
        "supervised": bool(index),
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
            [sha(ROOT / f) for f in ("entrenar624.py", "red624.py", "sim624.zip")],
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
