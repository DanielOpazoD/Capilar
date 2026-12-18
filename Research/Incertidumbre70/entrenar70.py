"""Tres modelos independientes con supervisión de las trayectorias y orden dentro de cada par."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from red70 import K, Net, loss


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


SHAPE = {
    "rgb": (38, 40, 3),
    "ref": (40, 3),
    "clean": (38, 13, 6),
    "vis": (38, 13),
    "label": (5,),
    "truth": (38, 30),
}


def prepare(device, root):
    data = {}
    with np.load(root / "banco70.npz", allow_pickle=False) as z:
        assert set(z) == {p + "_" + k for p in ("entrena", "verifica") for k in SHAPE}
        for name, n in (("entrena", 4416), ("verifica", 672)):
            bank = []
            for k, shape in SHAPE.items():
                x = z[name + "_" + k]
                assert x.shape == (n, *shape) and x.dtype == "float32" and np.isfinite(x).all()
                bank.append(torch.from_numpy(x).to(device))
            assert (
                bank[-2][:, 1].reshape(-1, 6)
                == torch.tensor([1.0, 0.0, 1.0, 0.0, 0.0, 0.0], device=device)
            ).all()
            data[name] = bank
    return data


def draw(data, batch):
    device = data[0].device
    n = batch // 6
    take = (
        6 * torch.randint(len(data[0]) // 6, (n, 1), device=device) + torch.arange(6, device=device)
    ).flatten()
    x, r, c, v, labs, truth = [p[take] for p in data]

    # El mismo aumento para todos los miembros de la mano, incluyendo los detenidos.
    def noise(*dims):
        return torch.randn((n, *dims), device=device).repeat_interleave(6, 0)

    gain = 1.0 + 0.038 * noise(1, 3) + 0.031 * noise(1, 1)
    offset = 0.38 * noise(1, 3)
    x = (x * gain[:, None] + offset[:, None] + 0.24 * noise(38, 40, 3)).clamp(0, 255)
    r = (r * gain + offset + 0.14 * noise(40, 3)).clamp(0, 255)
    c = c * (1.0 + 0.044 * noise(1, 1, 6))
    return x, r, c, v, labs, truth


def train(index, data, device, steps=4800, batch=120, limit=665.0):
    start = time.monotonic()
    torch.manual_seed(701467 + index)
    m = Net(index).to(device)
    optimizer = torch.optim.AdamW(
        m.parameters(), lr=0.00077, weight_decay=0.013, fused=device == "cuda"
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.00077, total_steps=steps, pct_start=0.08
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
        if i in (1, 100, steps) or i % 60 == 0 or (i % 20 == 0 and time.monotonic() - start > limit):
            m.eval()
            with torch.inference_mode():
                batches = zip(*(a.split(48) for a in data["verifica"]), strict=True)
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
        for k, f in [("program", "entrenar70.py"), ("model", "red70.py"), ("input", "banco70.npz")]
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
