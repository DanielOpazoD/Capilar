"""Entrenar una red por tarea con una sola GPU visible. No recibe el examen."""

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from red76 import FAMILIES, VIEWS, K, Net, loss


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


SHAPE = {"x": (38, 13, 24), "label": (5,), "truth": (38, 28)}


def prepare(device, root):
    data = {}
    with np.load(root / "banco74.npz", allow_pickle=False) as z:
        assert set(z) == {p + "_" + k for p in ("entrena", "verifica") for k in SHAPE}
        for name, n in (("entrena", 7104), ("verifica", 1248)):
            bank = []
            for k, shape in SHAPE.items():
                x = z[name + "_" + k]
                assert (
                    x.shape == (n, *shape)
                    and x.dtype == ("float16" if k == "x" else "float32")
                    and np.isfinite(x).all()
                )
                bank.append(torch.from_numpy(x).to(device).float())
            yes = bank[1][:, 1].reshape(-1, 6)
            i = 672 if name == "entrena" else 112
            assert (
                yes[:i] == torch.tensor([1.0, 0.0, 1.0, 0.0, 0.0, 0.0], device=device)
            ).all()
            assert (
                yes[i:] == torch.tensor([1.0, 0.0, 1.0, 0.0, 1.0, 1.0], device=device)
            ).all()
            data[name] = bank
    return data


def draw(data, batch, family):
    device = data[0].device
    n = batch // 6
    take = (
        6
        * torch.cat(
            [
                torch.randint(864, len(data[0]) // 6, (n // 2, 1), device=device),
                torch.randint(864, (n - n // 2, 1), device=device),
            ]
        )
        + torch.arange(6, device=device)
    ).flatten()
    x, labs, truth = [p[take] for p in data]

    def noise(*dims):
        return torch.randn((n, *dims), device=device).repeat_interleave(6, 0)

    # Ganancia, ruido y deriva compartidos. No alterar el orden dentro del sexteto.
    gain = 1 + 0.04 * noise(1, 1, 3)
    slope = (
        torch.linspace(0, 1, 38, device=device)[None, :, None, None]
        * 0.65
        * noise(1, 1, 3)
    )
    jitter = 0.18 * noise(38, 13, 3)
    x[..., :12] = (
        x[..., :12].reshape(batch, 38, 13, 4, 3) * gain.unsqueeze(3)
        + (jitter + slope).unsqueeze(3)
    ).flatten(-2)
    x[..., 12:15] *= gain
    if family % 3 != 1:
        # Deriva localizada y destello con el mismo perfil dentro de la mano.
        t = torch.linspace(0, 1, 38, device=device)[None, :, None, None]
        ramp = (t * 3 - 1.8).clamp(0, 1)
        pulse = torch.exp(-(((t - 0.73 - 0.16 * noise(1, 1, 1)) / 0.105) ** 2))
        local = 0.64 * noise(1, 1, 3) * ramp + 0.9 * noise(1, 1, 3) * pulse
        if family % 3 == 2:
            local = local + 0.65 * noise(1, 13, 1) * ramp
        x[..., :3] += local
        x[..., 9:12] += local
    # Imitación óptica de intensidad aleatoria, con el mismo factor en el sexteto.
    if family in (2, 3, 5, 6, 8, 9, 10):
        v = (x[:, :6, :, :3] - x[:, :6, :, 6:9]).mean((1, 2)).clamp(-25.0, 25.0)
        mask = (torch.arange(13, device=device) < 5).float()[
            None, None, :, None
        ] * 0.55 + 0.45
        amount = 0.038 * noise(1, 1, 1).clamp(-2.0, 2.0)
        ramp2 = (
            torch.linspace(-1.8, 1.2, 38, device=device).view(1, -1, 1, 1).clamp(0, 1)
        )
        dz = amount * ramp2 * mask * v[:, None, None, :]
        x[..., 0:3] += dz
        x[..., 9:12] += dz
    if family in (0, 2, 4, 5, 7, 8, 10):
        # Deriva temprana con posición y dirección cromática variables,
        # compartida por recuperaciones y controles. No usa el tiempo verdadero.
        start = 0.22 + 0.14 * noise(1, 1, 1)
        t = torch.linspace(0, 1, 38, device=device)[None, :, None, None]
        ramp = ((t - start) * 4.0).clamp(0, 1)
        color = (x[:, :4, :, :3] - x[:, :4, :, 6:9]).mean((1, 2), keepdim=True)
        dz = ramp * (
            0.042 * noise(1, 1, 1) * color.clamp(-25, 25) + 0.24 * noise(1, 1, 3)
        )
        dz = dz * (1 + 0.18 * noise(1, 13, 1))
        x[..., :3] += dz
        x[..., 9:12] += dz
    # En ciertos perfiles añadir la misma perturbación de bajo contraste al positivo
    # y a su detención. Escalar también los canales auxiliares y el objetivo de color.
    if family in (1, 3, 4, 6, 8, 10):
        alpha = (1 - 0.16 * noise(1, 1, 1).abs()).clamp(0.55, 1)
        x[..., 0:12] *= alpha
        x[..., 18:21] *= alpha
        truth[..., 14:] *= alpha[:, :, 0]
    # Tres perturbaciones independientes. El perfil se comparte dentro de la mano.
    t = torch.linspace(0, 1, 38, device=device)[None, :, None, None]
    start = (0.42 + 0.22 * noise(1, 1, 1)).clamp(0.03, 0.8)
    ramp = ((t - start) * 4).clamp(0, 1)
    pulse = torch.exp(-((t - start) / 0.12).square())
    fields = 0.65 * ramp * noise(1, 3, 3) + 0.92 * pulse * noise(1, 3, 3)
    a, b, c = fields.chunk(3, 2)
    mask = (torch.arange(13, device=device) < 5).float()[None, None, :, None]
    a = a * (0.56 + 0.44 * mask + 0.14 * noise(1, 13, 1))
    rest = x[..., 12:15] + 14

    def logcolor():
        return (
            (rest + x[..., :3]).clamp_min(1) / (rest + x[..., 6:9]).clamp_min(1)
        ).log()

    before = logcolor()
    x[..., :3] += a
    x[..., 9:12] += a
    x[..., 3:6] += b
    x[..., 6:9] += c
    delta = 240 * (logcolor() - before)
    x[..., 18:20] += delta[..., 1:] - delta[..., :1]
    return x, labs, truth, a[..., 1]


def train(index, data, device, steps=2640, batch=84, limit=175.0):
    start = time.monotonic()
    torch.manual_seed(761943 + index)
    m = Net(index).to(device)
    optimizer = torch.optim.AdamW(
        m.parameters(), lr=0.00060, weight_decay=0.013, fused=device == "cuda"
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.00060, total_steps=steps, pct_start=0.12
    )
    best = float("inf")
    history = []
    running = []
    for i in range(1, steps + 1):
        optimizer.zero_grad(set_to_none=True)
        v = loss(m, *draw(data["entrena"], batch, index // 3))
        v.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        optimizer.step()
        sched.step()
        running.append(v.detach())
        if (
            i in (1, 100, steps)
            or i % 120 == 0
            or (i % 20 == 0 and time.monotonic() - start > limit)
        ):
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
                state = {
                    k: w.detach().cpu().numpy().copy()
                    for k, w in m.state_dict().items()
                }
            history.append(
                dict(
                    step=i,
                    seconds=time.monotonic() - start,
                    loss=mean,
                    verification=score,
                )
            )
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        view=VIEWS[index // 3],
        family=FAMILIES[index % 3],
        causalCells=m.spatial,
        auxiliary=m.full,
        parameters=sum(v.numel() for v in m.parameters()),
        channels=K,
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(data["entrena"][0]),
        validation=len(data["verifica"][0]),
    )


def assign(group, worker):
    # Cinco redes por RTX, tres por L4. Cada familia aparece en los tres grupos.
    if group not in range(3) or worker not in range(3):
        raise ValueError("GPU desconocida")
    views = [[0, 3, 5, 8, 10], [1, 4, 7], [2, 6, 9]][group]
    return [3 * v + (worker + j) % 3 for j, v in enumerate(views)]


def main():
    from google.cloud import storage

    start = time.monotonic()
    root = Path(__file__).parent
    assert torch.cuda.is_available()
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    group = int(os.environ["GRUPO"])
    worker = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    indexes = assign(group, worker)
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(
        os.environ["PILOTO_SALIDA"]
    )
    sources = {
        k: sha(root / f)
        for k, f in [
            ("program", "entrenar76.py"),
            ("model", "red76.py"),
            ("clocks", "red75.py"),
            ("encoder", "red73.py"),
            ("base", "red74.py"),
            ("input", "banco74.npz"),
        ]
    }
    data = prepare("cuda", root)
    for index in indexes:
        fit(index, group, worker, store, data, sources, start)


def fit(index, group, worker, store, data, sources, start):
    store.blob(f"resultado/listo{index}").upload_from_string(
        b"1", if_generation_match=0, timeout=12
    )
    first = time.time()
    state, card = train(index, data, "cuda", limit=148 if group == 0 else 235)
    card.update(group=group, worker=worker)
    torch.cuda.synchronize()
    card.update(begin=first, end=time.time())
    out = Path("/tmp") / f"color{index}.npz"
    np.savez_compressed(out, **state)
    card.update(
        **sources,
        gpu=torch.cuda.get_device_name(0),
        torch=str(torch.__version__),
        cuda=torch.version.cuda,
        peakBytes=torch.cuda.max_memory_allocated(),
        sha256=sha(out),
        seconds=time.monotonic() - start,
    )
    report = out.with_suffix(".json")
    report.write_text(json.dumps(card, allow_nan=False))
    for p in (out, report):
        store.blob("resultado/" + p.name).upload_from_filename(
            str(p), if_generation_match=0, timeout=120
        )


if __name__ == "__main__":
    main()
