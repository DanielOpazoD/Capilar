"""Aprender qué aspecto tiene la luz que simula una recuperación. Solo entrenamiento y verificación."""

import json

import numpy as np
import torch
from capas66 import save, sha
from sensibilidad74 import alter
from torch import nn
from torch.nn import functional as F

from bancos75 import HERE, HOME
from cinetica75 import GRID, optics
from entrenar75 import prepare

WEIGHTS = HERE / "vigilancia.npz"


def variations(x, rng):
    a = x.astype("f")
    # Dos ventanas de inyección y tres perfiles espaciales de color por mano.
    n = len(x) // 6

    def draw(lo, hi):
        return rng.uniform(lo, hi, size=(n, 1, 1, 1)).astype("f").repeat(6, 0)

    start = draw(0.60, 6.4)
    u = np.maximum(0, (GRID[None, :, None, None].astype("f") - start) / draw(1.1, 3.1))
    pulse = u**2 * np.exp(2 * (1 - u))
    v = np.minimum(u, 1)
    ramp = (3 - 2 * v) * v**2
    area = np.arange(13)[None, None, :, None] < 5
    axis = np.median((a[:, :4, :, :3] - a[:, :4, :, 6:9]).mean(1), 1).clip(-27, 27)[
        :, None, None, :
    ]
    local = np.where(area, 1.0, draw(0.35, 0.92)).astype("f")
    kind = draw(0, 1)
    change = np.where(
        kind < 0.48,
        draw(0.045, 0.165) * axis * ramp,
        draw(1.25, 3.85) * np.array([0, 1, 0], "f") * pulse,
    )
    change = np.where(kind > 0.86, -0.35 * change, change) * local
    # Alterar área comprimida y lectura sin registrar. Recalcular la cromaticidad.
    b = a.copy()
    b[..., :3] -= change
    b[..., 9:12] -= change
    offset = 240 * np.log(
        (b[..., :3] + a[..., 12:15] + 14).clip(1)
        / (a[..., :3] + a[..., 12:15] + 14).clip(1)
    )
    b[..., 18:20] += offset[..., 1:] - offset[..., :1]
    return b


def describe(a):
    # La forma de la señal entre centro y periferia se compara en el mismo instante.
    z = optics(a)
    c = a[..., :3] - a[..., 6:9]
    color = c[..., 1:] - c[..., :1]
    med = np.median(color, axis=2)
    grad = color[:, :, :5].mean(2) - color[:, :, 5:].mean(2)
    scatter = np.median(np.abs(color - med[:, :, None, :]), 2)
    return np.concatenate((z, med / 9, grad / 3, scatter / 2), 2).clip(-4, 4)


class Judge(nn.Module):
    def __init__(self):
        super().__init__()
        self.frame = nn.Sequential(
            nn.Linear(48, 48), nn.LayerNorm(48), nn.SiLU(), nn.Linear(48, 32)
        )
        self.fusion = nn.Sequential(
            nn.Linear(32 * 10, 96),
            nn.LayerNorm(96),
            nn.SiLU(),
            nn.Dropout(0.16),
            nn.Linear(96, 4),
        )

    def forward(self, x):
        z = self.frame(x)
        t = (
            torch.cat([z[:, :1].expand(-1, 2, -1), z], 1)
            .reshape(len(z), 10, 4, 32)
            .mean(2)
        )
        return self.fusion(t.flatten(1))


def bank(data, rng, count):
    xs, lab, t = data

    def part(a):
        return np.stack(
            [describe(a)] + [describe(variations(a, rng)) for _ in range(count)]
        )

    obs = np.concatenate([part(v.numpy()) for v in xs.split(192)], 1)
    end = t[:, -3:, 13].mean(1)
    labels = torch.stack([lab[:, 0], lab[:, 1], end, t[:, :, 13].amin(1)], 1)
    return torch.from_numpy(obs), labels


def objective(model, a, lab):
    v, y, end, low = lab.unbind(1)
    vote, tail, floor, noise = model(a).unbind(1)

    # La salida no estima cuándo. Aprende el cruce y el color remanente relativo,
    # incluso en los clips con una falsa recuperación visible.
    def avg(x, w=v):
        return (x * w).sum() / w.sum().clamp_min(1.0)

    mask = v.view(-1, 6)
    good = mask[:, [0, 2]] * mask[:, [1, 3]]
    delta = vote.view(-1, 6)[:, [0, 2]] - vote.view(-1, 6)[:, [1, 3]]
    return (
        avg(F.binary_cross_entropy_with_logits(vote, y, reduction="none"))
        + 0.50 * avg(F.softplus(0.8 - delta), good)
        + 4
        * avg(
            (0.1 * tail - end).abs()
            + (0.1 * floor - low).abs()
            + 0.3 * (0.1 * F.softplus(noise) - (0.1 * tail - end).abs().detach()).abs()
        )
    )


def learn():
    torch.manual_seed(755322)
    rng = np.random.default_rng(755322)
    data = prepare("cpu", HOME)
    train, lab = bank(data["entrena"], rng, 4)
    val, ref = bank(data["verifica"], rng, 2)
    m = Judge()
    steps = 3200
    opt = torch.optim.AdamW(m.parameters(), lr=0.0016, weight_decay=0.03)
    sch = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=0.0016, total_steps=steps, pct_start=0.12
    )
    best = float("inf")
    trace = []
    print(train.shape, val.shape, flush=True)
    for i in range(1, steps + 1):
        rows = torch.cat([torch.randint(1184, (11,)), torch.randint(864, 1184, (9,))])
        idx = (rows[:, None] * 6 + torch.arange(6)[None, :]).flatten()
        variant = torch.randint(len(train), (len(rows),)).repeat_interleave(6)
        opt.zero_grad(set_to_none=True)
        loss = objective(m, train[variant, idx], lab[idx])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        sch.step()
        if i % 100 == 0:
            m.eval()
            with torch.inference_mode():
                score = float(torch.stack([objective(m, x, ref) for x in val]).mean())
                if score < best:
                    selected = i
                    best = score
                    np.savez_compressed(
                        WEIGHTS,
                        **{k: v.detach().numpy() for k, v in m.state_dict().items()},
                    )
                trace.append(dict(step=i, loss=score))
                print(i, score, flush=True)
            m.train()
    save(
        HERE / "Vigilancia.json",
        dict(
            train=list(train.shape),
            verification=list(val.shape),
            selected=selected,
            trace=trace,
            sha=sha(WEIGHTS),
        ),
    )


@torch.inference_mode()
def analyze(xs):
    model = Judge()
    assert sha(WEIGHTS) == json.loads((HERE / "Vigilancia.json").read_text())["sha"]
    with np.load(WEIGHTS, allow_pickle=False) as z:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in z.items()})
    model.eval()
    out = []
    for i in range(0, len(xs), 192):
        a = xs[i : i + 192].astype("f")
        raw = np.concatenate([a, alter(a, 0.75, 3.0, 0.085), alter(a, 4.0, 8.0, 0.085)])
        y = model(torch.from_numpy(describe(raw))).reshape(3, len(a), 4)
        assert torch.isfinite(y).all()
        for v in y.transpose(0, 1):
            out.append(
                dict(
                    z=float(v[0, 0]),
                    minZ=float(v[:, 0].min()),
                    end=float(0.10 * v[0, 1]),
                    floor=float(0.10 * v[0, 2]),
                    upper=float(0.10 * (v[:, 1] + F.softplus(v[:, 3])).max()),
                )
            )
    return out


if __name__ == "__main__":
    torch.set_num_threads(2)
    learn()
