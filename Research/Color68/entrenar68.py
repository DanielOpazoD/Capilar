"""Aprender en una GPU por variante. Pares ópticos y perfiles de perfusión comparten aumentos."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from red68 import K, Net, loss


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco68.npz", allow_pickle=False) as z:
        assert len(z.files) == 10
        for name, n in (("entrena", 5376), ("verifica", 640)):
            bank = []
            for key, dims in zip(
                ("pix", "rest", "clean", "z", "g"),
                ((64, 40, 3), (40, 3), (64, 13, 3), (64, 13, 2), (64, 6)),
            ):
                a = z[name + "_" + key]
                assert a.shape == (n, *dims) and a.dtype == np.float32 and np.isfinite(a).all()
                bank.append(torch.from_numpy(a).to(device))
            assert (bank[-1][::8, 0, 4] >= 6.0).all() and (bank[-1][1::8, 0, 4] < 0).all()
            data[name] = bank
    return data


def draw(data, batch):
    n = batch // 8
    device = data[0].device
    select = (
        8 * torch.randint(len(data[0]) // 8, (n, 1), device=device) + torch.arange(8, device=device)
    ).flatten()
    x, ref, clean, z, g = [part[select] for part in data]
    # Mantener el mismo cambio de balance y la misma exposición de toda la familia, incluido su reposo.
    gain = (0.95 + 0.10 * torch.rand(n, 1, 3, device=device)).repeat_interleave(8, 0)
    expo = (0.96 + 0.08 * torch.rand(n, 1, 1, device=device)).repeat_interleave(8, 0)
    power = (0.94 + 0.12 * torch.rand(n, 1, 1, device=device)).repeat_interleave(8, 0)

    def adjust(v):
        return (
            255.0 * (v / 255.0).clamp(0.0, 1.0) ** power[:, None] * gain[:, None] * expo[:, None]
        ).clamp(0.0, 255.0)

    return adjust(x), adjust(ref[:, None])[:, 0], clean, z, g


def train(index, data, device, steps=10800, batch=64, limit=665.0):
    start = time.monotonic()
    torch.manual_seed(681467 + index)
    m = Net(index).to(device)
    optimizer = torch.optim.AdamW(m.parameters(), lr=0.0011, weight_decay=0.013, fused=device == "cuda")
    sched = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0011, total_steps=steps, pct_start=0.08
    )
    best = float("inf")
    history = []
    running = []
    for i in range(1, steps + 1):
        optimizer.zero_grad(set_to_none=True)
        v = loss(m, *draw(data["entrena"], batch))
        v.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        optimizer.step()
        sched.step()
        running.append(v.detach())
        if i in (1, 100, steps) or i % 360 == 0 or (i % 20 == 0 and time.monotonic() - start > limit):
            m.eval()
            with torch.inference_mode():
                batches = zip(*(a.split(64) for a in data["verifica"]), strict=True)
                score = torch.stack([loss(m, *p) for p in batches]).mean().item()
            m.train()
            mean = torch.stack(running).mean().item()
            running = []
            assert np.isfinite(score + mean)
            if score < best:
                best = score
                selected = i
                state = {k: w.detach().cpu().numpy().copy() for k, w in m.state_dict().items()}
            history.append(
                dict(step=i, seconds=time.monotonic() - start, loss=mean, verification=score)
            )
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        parameters=sum(v.numel() for v in m.parameters()),
        channels=K,
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        lookback=m.lookback,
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
        for k, f in [("program", "entrenar68.py"), ("model", "red68.py"), ("input", "banco68.npz")]
    }
    data = prepare("cuda", root)
    state, card = train(index, data, "cuda")
    out = Path("/tmp") / f"color{index}.npz"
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
