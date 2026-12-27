"""Una tarea por GPU. Los datos se simulan en la tarea, nunca se suben grabaciones."""

import hashlib
import json
import os
from pathlib import Path
import sys
import time

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sim609.zip"))
import numpy as np
from muestras609 import make


def train(
    index, root=ROOT, steps=8200, families=4096, batch=128, device="cuda", limit=620
):
    t0 = time.monotonic()
    start = 6300000 + max(0, index - 1) * 5000
    # Las variantes 0 y 1 son una ablación con idénticas familias e inicialización.
    seed = 97230 + max(0, index - 1)
    data = make(start, families, 3 if device == "cuda" else 0)
    import torch
    from torch.nn import functional as F
    from red609 import Restorer

    torch.set_num_threads(2)
    torch.manual_seed(seed)
    if device == "cuda":
        assert torch.cuda.is_available()
        torch.backends.cudnn.allow_tf32 = True
        torch.set_float32_matmul_precision("high")
    tensors = [torch.as_tensor(x, device=device) for x in data]
    del data
    model = Restorer().to(device)
    opt = torch.optim.AdamW(
        model.parameters(), lr=0.0015, weight_decay=0.01, fused=device == "cuda"
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=0.0016, total_steps=steps, pct_start=0.065
    )

    def huber(x, y, beta):
        return F.smooth_l1_loss(x, y, beta=beta, reduction="none")

    assert batch % 8 == 0
    cw = [0.0, 14.0, 22.0, 10.0][index]
    rank = [0.0, 0.0, 0.16, 0.32][index]
    records = []
    elapsed = time.monotonic() - t0
    print("Inicio de entrenamiento", index, elapsed, flush=True)
    for i in range(steps):
        ids = torch.randint(families, (batch // 8,), device=device)
        z, q, pos, y, p, k = [x.index_select(0, ids).flatten(0, 1) for x in tensors]
        # Cada ejemplo se codifica por separado. No hay normalización entre hermanos.
        if index == 3:
            pos = pos.masked_fill(
                torch.rand((batch, 1, 1), device=device) < 0.08, torch.nan
            )
        opt.zero_grad(set_to_none=True)
        with torch.autocast(
            device_type=device, enabled=device == "cuda", dtype=torch.bfloat16
        ):
            c, curve, logit, t = model(z, q, pos)
        c, curve, logit, t = c.float(), curve.float(), logit.float(), t.float()
        color = huber(c, y, 0.035).mean()
        residual = huber(c.mean(2), y.mean(2), 0.012).mean()
        path = (huber(curve, p, 0.025) * k[:, 1:2]).mean() * 2
        tail = (huber(curve[:, 55:], p[:, 55:], 0.012) * k[:, 1:2]).mean() * 2
        cls = F.binary_cross_entropy_with_logits(logit, k[:, :3], reduction="none")
        cls = cls[:, 0].mean() + 0.45 * cls[:, 1].mean() + 0.55 * cls[:, 2].mean()
        dt = huber(t.reshape(-1)[::8], k[::8, 3], 0.18).mean()
        # Pérdida de orden solo completa frente a compensada, sin incluir copias.
        order = F.softplus(0.4 - logit[::8, 0] + logit[6::8, 0]).mean()
        loss = (
            cw * (color + 0.4 * residual)
            + 4 * path
            + 2 * tail
            + cls
            + 0.32 * dt
            + rank * order
        )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
        opt.step()
        schedule.step()
        if i % 400 == 0 or i + 1 == steps:
            values = [float(v.detach()) for v in [loss, color, path, cls, dt, order]]
            assert np.isfinite(values).all()
            records.append([i + 1, *values])
            print(i + 1, values, flush=True)
            if time.monotonic() - t0 > limit:
                break
    state = {name: v.detach().cpu().numpy() for name, v in model.state_dict().items()}
    return state, dict(
        index=index,
        steps=i + 1,
        batch=batch,
        families=families,
        seed=seed,
        first=start,
        colorWeight=cw,
        rankingWeight=rank,
        history=records,
        setup=elapsed,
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
            [sha(ROOT / f) for f in ("entrenar609.py", "red609.py", "sim609.zip")],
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
