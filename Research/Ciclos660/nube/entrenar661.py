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
sys.path.insert(0, str(ROOT / "sim661.zip"))
import numpy as np
from muestras609 import make


def expose(z, q, pos, ideal, index):
    """El segundo miembro incluye procesado temporal. Ambos pueden ver deriva.

    Las ocho escenas de una familia reciben el mismo campo externo.
    No se leen el tiempo verdadero ni la clase para construirlo.
    """
    import torch
    from dominio596 import XY
    from exposicion623 import camera

    from red661 import fingerprint as observe

    n, dev = len(z) // 8, z.device
    t = torch.arange(101, device=dev)[None, :, None] / 10
    xy = torch.as_tensor(XY, device=dev, dtype=z.dtype)

    def draw(a, b, k=1):
        return a + (b - a) * torch.rand(n, 1, k, device=dev)

    def view(prob):
        direction = torch.where(draw(0, 1) < 0.5, -1.0, 1.0)
        amp = draw(0.06, 0.86) * direction * (draw(0, 1) < prob)
        center = draw(-0.72, 0.72, 2)
        radius = ((xy[None] - center) / draw(0.35, 1.05, 2)).square().sum(2)
        spot = (-0.5 * radius).exp()[:, None]
        spot = torch.where(draw(0, 1) < 0.45, 1 - spot, spot)
        levels = draw(0.05, 0.65)
        ramp = 1 - (-(t - draw(0.0, 1.9)).relu() / draw(0.5, 5)).exp()
        fall = torch.where(
            draw(0, 1) < 0.48,
            (-(t - draw(3.8, 8.8)).relu() / draw(0.45, 2.2)).exp(),
            1.0,
        )
        wave = 0.09 * torch.sin(t * draw(0.5, 1.6))
        change = amp * ramp * (fall + wave) * (levels + (1 - levels) * spot)
        slope = draw(0.4, 2.45)
        # En parte del entrenamiento hay una componente verde y derivas
        # que no se pueden aproximar por un cambio cálido-frío.
        if index >= 2:
            slope = torch.where(draw(0, 1) < 0.24, draw(-1.4, 0.3), slope)
        gain = torch.stack((change, -slope * change, draw(-0.28, 0.28) * change), 3)
        sample = z.clone()
        sample[:, 20:] += gain.repeat_interleave(8, 0)
        return sample

    raw = view([0.34, 0.34, 0.52, 0.52][index])
    alt = view([0.46, 0.46, 0.72, 0.72][index])
    processed = camera(alt)
    a, b = observe(raw, q, pos), observe(processed, q, pos)
    tissue = ideal[:, :, :, 0].mean(2)
    before = alt[:, 20:, :13, 0].mean(2)
    y0 = torch.stack((tissue, a[:, :, 96] - tissue, torch.zeros_like(tissue)), 2)
    y1 = torch.stack((tissue, before - tissue, b[:, :, 96] - before), 2)
    return torch.stack((a, b), 1), torch.stack((y0, y1), 1)


def optical_loss(logits):
    """Tejido frente a sombra, brillo o copia, campo extendido y giro."""
    import torch
    from torch.nn import functional as F

    row = torch.arange(len(logits), device=logits.device) // 2 % 8
    target = torch.where((row >= 2) & (row <= 5), row - 1, 0)
    margin = logits[:, 0] - logits[:, 1:].logsumexp(1)
    matched = margin.reshape(-1, 8, 2)
    # Una copia óptica idéntica y una llegada son indistinguibles.
    # No se fuerza un margen por pares sobre el canal de brillo o copia.
    difficult = matched[:, [2, 4, 5]] - matched[:, 0:1]
    loss = F.cross_entropy(logits, target) + 0.26 * F.softplus(1 + difficult).mean()
    consistency = F.smooth_l1_loss(margin[::2].tanh(), margin[1::2].tanh(), beta=0.12)
    return loss + 0.14 * consistency


def temporal_loss(outputs, phase, label, grid, width):
    """Contrastar curvas de llegada, pausa y cruce posterior a ocho segundos."""
    import torch
    from torch.nn import functional as F

    logits, level, partial, divergence, density, t = outputs
    device = t.device

    # Solo tejido. Para cada par la llegada y el freno se reconstruyen
    # a partir de una observación, sin la observación gemela en el modelo.
    def select(a):
        return a.reshape(-1, 8, 2, *a.shape[1:])[:, [0, 1, 6, 7]]

    ref = select(phase)
    full = ref[:, :1]
    limited = ref[:, 2:3]
    arrivals = select(level)
    corrected = select(partial)
    # En una detención pura, el control que falta es esa misma detención.
    partial_target = torch.cat((limited, ref[:, 1:2], limited), 1)
    curve = F.smooth_l1_loss(
        arrivals[:, :3], full.expand_as(arrivals[:, :3]), beta=0.012
    )
    curve += F.smooth_l1_loss(corrected[:, :3], partial_target, beta=0.012)
    diff = select(divergence)
    on = ((full - ref[:, :3]) > 0.025).float()
    onset = F.binary_cross_entropy_with_logits(diff[:, :3], on)
    cls = select(logits)
    kinds = torch.arange(4, device=device).view(1, 4, 1).expand_as(cls[:, :, :, 0])
    category = F.cross_entropy(cls.reshape(-1, 4), kinds.reshape(-1))
    contrast = cls[:, :, :, 0] - cls[:, :, :, 2]
    rank = F.softplus(0.8 - contrast[:, 0] + contrast[:, 2]).mean()
    truth = select(label[:, 3])[:, 0]
    result = select(t)[:, 0]
    goal = (-0.5 * ((grid - truth[:, :, None]) / width) ** 2).softmax(-1)
    clock = -(goal * select(density)[:, 0].log_softmax(-1)).sum(-1).mean()
    timing = F.smooth_l1_loss(result, truth, beta=0.055)
    same = F.smooth_l1_loss(result[:, 0], result[:, 1], beta=0.06)
    return (
        category
        + 0.56 * rank
        + 4 * curve
        + 0.65 * onset
        + 0.19 * clock
        + 1.55 * timing
        + 0.32 * same
    )


def train(index, steps=14000, families=8192, batch=128, device="cuda", limit=680):
    t0 = time.monotonic()
    start = 13110000 + (index // 2) * 20000
    seed = 101661 + index // 2
    z, q, pos, y, path, label = make(start, families, 3 if device == "cuda" else 0)
    import torch

    from red661 import WIDTH, Specialist

    torch.set_num_threads(2)
    torch.manual_seed(seed)
    use_cuda = device == "cuda"
    if use_cuda:
        assert torch.cuda.is_available()
    x = torch.empty((families, 8, 2, 101, WIDTH), device=device)
    target = torch.empty((families, 8, 2, 101, 3), device=device)
    for i in range(0, families, 32):
        sel = slice(i, i + 32)
        f, u = expose(
            *[
                torch.as_tensor(a[sel], device=device).flatten(0, 1)
                for a in (z, q, pos, y)
            ],
            index,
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
    net = Specialist(index % 2 == 0).to(device)
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=0.0014, weight_decay=0.015, fused=use_cuda
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0014, total_steps=steps, pct_start=0.08
    )
    assert batch % 16 == 0

    width = 0.105
    elapsed = time.monotonic() - t0
    records = []
    print("Preparación", index, elapsed, flush=True)
    for i in range(steps):
        ids = torch.randint(families, (batch // 16,), device=device)
        f = tensors[0].index_select(0, ids).flatten(0, 2)
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_cuda, dtype=torch.bfloat16):
            out = net(f)
        if index % 2:
            p, k = [
                a.index_select(0, ids).flatten(0, 1).repeat_interleave(2, dim=0)
                for a in tensors[2:]
            ]
            loss = temporal_loss(out, p, k, net.grid, width)
        else:
            loss = optical_loss(out)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2)
        optimizer.step()
        schedule.step()
        if i % 500 == 0 or i + 1 == steps:
            value = float(loss.detach())
            assert np.isfinite(value)
            records.append([i + 1, value])
            print(index, i + 1, value, flush=True)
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
        "supervised": True,
        "competing": bool(index % 2),
        "drift": True,
        "width": width,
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
            [sha(ROOT / f) for f in ("entrenar661.py", "red661.py", "sim661.zip")],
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
