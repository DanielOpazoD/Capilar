"""Tres inicializaciones y escalas en CUDA. Solo secuencias simuladas."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from red67 import K, Net, loss


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco67.npz", allow_pickle=False) as z:
        assert len(z.files) == 6
        for prefix, n in [("entrena", 2048), ("verifica", 256)]:
            x, y, g = [torch.from_numpy(z[prefix + "_" + k]).to(device) for k in ("rgb", "z", "g")]
            assert x.shape == (n, 64, 80, 48, 3) and x.dtype == torch.uint8
            assert y.shape == (n, 64, K, 4) and g.shape == (n, 64, 6)
            assert torch.isfinite(y).all() and torch.isfinite(g).all()
            assert (g[::4, 0, 4] >= 6.0).all() and (g[1::4, 0, 4] < 0).all()
            data[prefix] = x, y, g
    return data


def draw(data, batch):
    # Lotes de cuatro con el par identificado. Aumento compartido para evitar etiquetas indirectas.
    x, y, g = data
    d = x.device
    ids = (
        4 * torch.randint(len(x) // 4, (batch // 4, 1), device=d) + torch.arange(4, device=d)
    ).flatten()
    g = g[ids]
    shift = torch.rand(batch // 4, 2, device=d).repeat_interleave(4, 0)
    first = ((g[:, :, 1] < (-1.55 + 0.94 * shift[:, 0:1])) * (g[:, :, 0] > 0)).sum(1) * (
        shift[:, 1] < 0.30
    )
    idx = (torch.arange(64, device=d)[None, :] + first[:, None]).clamp_max(63)
    y = y[ids[:, None], idx]
    x = x[ids[:, None], idx]
    select = torch.arange(batch, device=d)[:, None]
    g = g[select, idx]
    invalid = torch.arange(64, device=d)[None, :] + first[:, None] >= 64
    g[:, :, 0] *= ~invalid
    if torch.rand(1).item() < 0.5:
        x = x.flip(3)
        y = y[:, :, [0, 3, 2, 1, 4, 9, 8, 7, 6, 5, 12, 11, 10]]
        y[:, :, :, 0] = 47.0 - y[:, :, :, 0]
    gain = (torch.rand(batch // 4, 1, 1, 1, 3, device=d) - 0.5).repeat_interleave(4, 0)
    factor = (torch.rand(batch // 4, 1, 1, 1, 1, device=d) - 0.5).repeat_interleave(4, 0)
    return (x.float() * (1.0 + gain * 0.10 + factor * 0.14)).clamp(0, 255), y, g


def train(index, data, device, steps=5400, batch=12, limit=630.0):
    start = time.monotonic()
    torch.manual_seed(67120 + index)
    model = Net(index).to(device)
    cuda = device == "cuda"
    if cuda:
        model = model.to(memory_format=torch.channels_last)
    optim = torch.optim.AdamW(model.parameters(), lr=0.00115, weight_decay=0.012, fused=cuda)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        optim, max_lr=0.00115, total_steps=steps, pct_start=0.075
    )

    @torch.no_grad()
    def check():
        model.eval()
        v = torch.stack(
            [loss(model, *part, paired=True) for part in zip(*(v.split(12) for v in data["verifica"]))]
        ).mean()
        model.train()
        return v.item()

    best = float("inf")
    history = []
    running = []
    for i in range(1, steps + 1):
        x, z, g = draw(data["entrena"], batch)
        optim.zero_grad(set_to_none=True)
        value = loss(model, x, z, g, paired=True)
        value.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optim.step()
        sched.step()
        running.append(value.detach())
        if i in (1, 100, steps) or i % 300 == 0 or (i % 20 == 0 and time.monotonic() - start > limit):
            v = check()
            mean = torch.stack(running).mean().item()
            running = []
            if not np.isfinite(v + mean):
                raise ValueError("Pérdida no finita")
            if v < best:
                state = {k: w.detach().cpu().numpy().copy() for k, w in model.state_dict().items()}
                best = v
                selected = i
            history.append(dict(step=i, seconds=time.monotonic() - start, loss=mean, verification=v))
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        parameters=sum(p.numel() for p in model.parameters()),
        channels=K,
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(data["entrena"][0]),
        validation=len(data["verifica"][0]),
    )


def main():
    from google.cloud import storage

    start = time.monotonic()
    root = Path(__file__).parent
    assert torch.cuda.is_available()
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    index = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    sources = {
        k: sha(root / f)
        for k, f in [("program", "entrenar67.py"), ("model", "red67.py"), ("input", "banco67.npz")]
    }
    data = prepare("cuda", root)
    state, card = train(index, data, "cuda")
    out = Path("/tmp") / f"zonas{index}.npz"
    np.savez_compressed(out, **state)
    card.update(
        **sources,
        gpu=torch.cuda.get_device_name(0),
        torch=str(torch.__version__),
        cuda=torch.version.cuda,
        sha256=sha(out),
        seconds=time.monotonic() - start,
    )
    report = out.with_suffix(".json")
    report.write_text(json.dumps(card, allow_nan=False))
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(os.environ["PILOTO_SALIDA"])
    for p in (out, report):
        store.blob("resultado/" + p.name).upload_from_filename(
            str(p), if_generation_match=0, timeout=120
        )


if __name__ == "__main__":
    main()
