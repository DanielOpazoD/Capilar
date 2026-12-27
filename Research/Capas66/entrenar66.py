"""Una tarea por red, con verificación separada por mano. El trabajador solo recibe simulaciones."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from red66 import CHANNELS, Net, loss, reference


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco66.npz", allow_pickle=False) as z:
        assert len(z.files) == 6
        for prefix, n in [("entrena", 512), ("verifica", 64)]:
            x, y, g = [torch.from_numpy(z[prefix + "_" + k]).to(device) for k in "xyg"]
            assert (
                x.shape == (n, 64, 80, 48, 3)
                and y.shape == (n, 64, 80, 48, 7)
                and g.shape == (n, 64, 4)
            )
            assert x.dtype == y.dtype == torch.uint8 and torch.isfinite(g).all()
            assert (g[:, :, 0].sum(1) >= 50).all()
            data[prefix] = x, y, g
    return data


def augment(x, y):
    # Mismo volteo y ganancia en cada fotograma, sin introducir una señal temporal nueva.
    if torch.rand(1).item() < 0.5:
        x, y = x.flip(3), y.flip(3)

    def draw(n):
        return torch.rand((len(x), 1, 1, 1, n), device=x.device) - 0.5

    gain = (1.0 + 0.16 * draw(1)) * (1.0 + 0.09 * draw(3))
    x = (x.float() * gain + draw(3) * 3.0).clamp(0.0, 255.0)
    return x, y


def train(index, data, device, steps=3200, batch=8, limit=660.0):
    start = time.monotonic()
    cuda = device == "cuda"
    torch.manual_seed(66110 + index)
    model = Net(index).to(device)
    if cuda:
        model = model.to(memory_format=torch.channels_last)
    optim = torch.optim.AdamW(model.parameters(), lr=0.0014, weight_decay=0.012, fused=cuda)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optim, max_lr=0.0014, total_steps=steps, pct_start=0.08
    )
    x, y, g = data["entrena"]
    vx, vy, vg = data["verifica"]
    best = float("inf")
    history = []
    state = None

    def error(a, b, c):
        truth, good = reference(b, a)
        with torch.autocast("cuda", enabled=cuda, dtype=torch.bfloat16):
            maps, scores = model(a)
        return loss(maps, scores, truth, good, c)

    @torch.no_grad()
    def validation():
        model.eval()
        values = [error(a, b, c) for a, b, c in zip(vx.split(batch), vy.split(batch), vg.split(batch))]
        model.train()
        return torch.stack(values).mean().item()

    running = []
    for i in range(1, steps + 1):
        ids = torch.randint(len(x), (batch,), device=device)
        a, b = augment(x[ids], y[ids])
        optim.zero_grad(set_to_none=True)
        value = error(a, b, g[ids])
        value.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.5)
        optim.step()
        schedule.step()
        running.append(value.detach())
        if i in (1, 50, steps) or i % 200 == 0 or (i % 25 == 0 and time.monotonic() - start > limit):
            v = validation()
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
        channels=len(CHANNELS),
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(x),
        validation=len(vx),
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
        for k, f in [("program", "entrenar66.py"), ("model", "red66.py"), ("input", "banco66.npz")]
    }
    data = prepare("cuda", root)
    state, card = train(index, data, "cuda")
    out = Path("/tmp") / f"capas{index}.npz"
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
