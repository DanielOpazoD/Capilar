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
sys.path.insert(0, str(ROOT / "sim654.zip"))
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

    from red654 import fingerprint as observe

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


def late_target(phase):
    """Interpola el primer cruce observable, válido solo donde late vale uno."""
    i = (phase < 0.9).long().sum(1).clamp(1, 100)[:, None]
    lo = phase.gather(1, i - 1)
    hi = phase.gather(1, i)
    step = ((0.9 - lo) / (hi - lo).clamp_min(1e-6)).clamp(0, 1)
    return ((i - 1 + step) / 10).squeeze(1)


def teach(x, p):
    """Solo para entrenamiento. Diferencias con el miembro que recupera por completo."""
    # Cada fila se observa de forma independiente dentro de la red. Las
    # etiquetas para el control y la llegada se calculan después del forward.
    import torch

    signal = x[:, :, :3].reshape(-1, 8, 2, 101, 3)
    phase = p.reshape(-1, 8, 2, 101)
    gap = phase[:, :1] - phase
    hidden = (signal - signal[:, :1]) * 18.0
    # Signo y magnitud del cambio de color y de la fase incumplida.
    return torch.cat(
        (hidden.clamp(-2, 2), (gap * 10).clamp(-2, 2).unsqueeze(-1)), -1
    ).reshape(-1, 101, 4)


def distill(head, x, p, labels, index):
    """Distinguir la recuperación real de los controles difíciles y evaluar el déficit."""
    from torch.nn import functional as F

    targets = teach(x, p)
    mask = (labels[:, 0] + labels[:, 2])[:, None]
    residual = F.smooth_l1_loss(
        head[:, :, :4], targets, beta=0.08, reduction="none"
    ).mean(2)
    # Dar más peso al periodo en el que se separan las trayectorias.
    time_weight = 0.25 + 1.75 * (p > 0.68)
    discrepancy = (residual * mask * time_weight).mean()
    onset = (targets[:, :, 3].abs() * 3).clamp_max(1) * labels[:, 2:3]
    event = F.binary_cross_entropy_with_logits(head[:, :, 4], onset, reduction="none")
    logits = head[:, 50:, 5].mean(1)
    base = F.binary_cross_entropy_with_logits(logits, labels[:, 0])
    matched = logits.reshape(-1, 8, 2)
    better = matched[:, 0:1] - matched[:, 1:]
    competing = F.softplus(1.25 - better)
    hardest = competing.max(1).values.mean()
    paired = competing[:, 5].mean()
    # La red de control usa el mismo clasificador con pérdida por observación.
    strength = [1.0, 1.0, 0.9, 0.9][index]
    extra = (
        (event * (1 + mask)).mean() + 3 * discrepancy + 0.6 * paired + 0.35 * hardest
    )
    return base + strength * extra


def train(index, steps=15000, families=8192, batch=128, device="cuda", limit=680):
    t0 = time.monotonic()
    start = 12000000 + (index // 2) * 20000
    seed = 101654 + index // 2
    z, q, pos, y, path, label = make(start, families, 3 if device == "cuda" else 0)
    import torch
    from torch.nn import functional as F

    from red654 import WIDTH, Single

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
    ideal = torch.as_tensor(y, device=device)
    del z, q, pos, y, f, u
    tensors = [
        x,
        target,
        torch.as_tensor(path, device=device),
        torch.as_tensor(label, device=device),
    ]
    if use_cuda:
        torch.set_float32_matmul_precision("high")
    net = Single().to(device)
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=0.0014, weight_decay=0.015, fused=use_cuda
    )
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.0014, total_steps=steps, pct_start=0.08
    )
    assert batch % 16 == 0
    width = [0.09, 0.09, 0.10, 0.10][index]
    rank = [0.45, 0.45, 0.55, 0.55][index]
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
            logit, density, t, phase, color, mix, fixed = net(f)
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
        cls = cls[0] + 0.35 * cls[1] + 0.60 * cls[2] + 0.26 * cls[3] + 0.1 * cls[4]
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
        invariant = F.smooth_l1_loss(color[::2, :, 0], color[1::2, :, 0], beta=0.02)
        stable = F.smooth_l1_loss(yes[::2], yes[1::2], beta=0.08)
        separate = terms[0] + terms[1] + 2 * terms[2] + closure + 0.5 * invariant
        loss = (
            cls + rank * order + 0.16 * ce + 0.85 * timing + 3 * curve + 0.24 * stable
        )
        # Más resolución a partir de la segunda mitad de la recuperación.
        tail = F.smooth_l1_loss(phase, p, beta=0.009, reduction="none")
        weight = (p > 0.74) * (p < 0.975) * k[:, 1:2]
        boundary = (tail * weight).sum() / weight.sum().clamp_min(1)
        loss = loss + 1.35 * separate + 1.4 * boundary
        gain = [0.8, 0.8, 1.0, 1.0][index]
        loss = loss + gain * distill(mix, f, p, k, index)
        extra = late_target(p)
        late_weight = [0.55, 0.55, 0.70, 0.70][index]
        lt = (-0.5 * ((net.grid - extra[:, None]) / width) ** 2).softmax(1)
        timing_late = F.smooth_l1_loss(t, extra, beta=0.075, reduction="none")
        shape_late = -(density.log_softmax(1) * lt).sum(1)
        loss = loss + late_weight * (
            (0.75 * timing_late + 0.125 * shape_late) * late
        ).sum() / late.sum().clamp_min(1)
        # Mismas entradas, inicialización y redes en los dos brazos.
        # El control aprende los tres canales del promedio. En el otro
        # brazo se añaden los gradientes de cada parche y la invariancia
        # de la reconstrucción a un cambio de luz y de procesado.
        target_map = (
            ideal.index_select(0, ids).flatten(0, 1).repeat_interleave(2, dim=0)
        )
        center = fixed.mean(2)
        actual = target_map.mean(2)
        loss = loss + 1.5 * F.smooth_l1_loss(center, actual, beta=0.025)
        if index % 2:
            detail = fixed - center[:, :, None]
            expected = target_map - actual[:, :, None]
            cost = F.smooth_l1_loss(detail, expected, beta=0.01, reduction="none")
            late_emphasis = 1.0 + 2.0 * ((p > 0.7) & (p < 0.99)).float()
            regional = (cost.mean((2, 3)) * late_emphasis).mean()
            same = F.smooth_l1_loss(fixed[::2], fixed[1::2], beta=0.015)
            anchor = target_map[:, :3].mean(1, keepdim=True)
            power = anchor.square().sum(3)
            # Penalizar el error en la dirección de absorción tisular.
            miss = ((fixed - target_map) * anchor).sum(3) / (power + 0.025)
            axial = (miss.square() + 0.0001).sqrt().mean()
            loss = loss + 4 * regional + 0.8 * same + 1.3 * axial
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
        "supervised": True,
        "regional": bool(index % 2),
        "drift": True,
        "lateWeight": late_weight,
        "mixedWeight": gain,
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
            [sha(ROOT / f) for f in ("entrenar654.py", "red654.py", "sim654.zip")],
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
