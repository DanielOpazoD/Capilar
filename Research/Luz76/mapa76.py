"""Comprobación ortogonal de los gradientes. Sin reloj, coordenadas del simulador ni redes antiguas."""

import json
from functools import lru_cache

import numpy as np
import torch
from capas66 import save, sha
from torch import nn
from torch.nn import functional as F

from bancos76 import HERE, HOME
from entrenar76 import prepare

WEIGHTS = HERE / "mapa.npz"


def spatial(x):
    # Por instante y color, interpolar la contribución del anillo entre vecinos opuestos.
    c, adj, shaft, plain, base = x[..., :15].chunk(5, -1)
    ring = adj[:, :, 5:]
    light = (ring + ring.roll(4, 2)) * 0.5
    static = light.mean(2, keepdim=True)
    halo = torch.cat([static, light[:, :, :4], ring], 2)

    # Cambios comunes de luz cancelados por diferencia y por cromaticidad.
    def chrom(a):
        return torch.cat([a, a[..., 1:] - a[..., :1]], 3)

    def regions(a):
        center = a[:, :, :5].mean(2)
        edge = a[:, :, 5:].mean(2)
        return torch.cat(
            [center / 12, edge / 12, (center - edge) / 4, a.std(2, correction=0) / 4], 2
        )

    rel = chrom(c - shaft)
    d = chrom(c - halo)
    log = 240 * torch.log(((base + c + 14).clamp_min(1)) / (base + 14).clamp_min(1))
    density = log[..., 1:] - log[..., :1]
    obs = torch.cat(
        [
            regions(rel),
            regions(d),
            regions(chrom(plain - shaft)),
            regions(density) / 2,
            (ring - shaft[:, :, :1]).mean(2) / 8,
            ring.std(2, correction=0) / 5,
            shaft[:, :, 0] / 12,
            x[..., 15:18].mean(2) / 3,
        ],
        2,
    )
    return obs.clamp(-5, 5)


def interventions(x, gen):
    # Intervención sin acceso al T90, compartida dentro de cada sexteto.
    def u(a, b, n=1):
        return (
            a + (b - a) * torch.rand(len(x) // 6, 1, 1, n, generator=gen)
        ).repeat_interleave(6, 0)

    t = torch.linspace(0.5, 9.75, 38).reshape(1, -1, 1, 1)
    p = ((t - u(0.5, 6.7)) / u(0.7, 3.6)).clamp_min(0)
    r = p.clamp_max(1)
    ramp = r.square() * (3 - 2 * r)
    pulse = p.square() * (2 * (1 - p)).exp()
    axis = (
        (x[:, :3, :, :3] - x[:, :3, :, 6:9]).mean((1, 2), keepdim=True).clamp(-26, 26)
    )
    m = torch.where(torch.arange(13)[None, None, :, None] < 5, 1.0, u(0.28, 0.95))
    a = torch.where(
        u(0, 1) < 0.52,
        u(0.03, 0.16) * ramp * axis,
        u(1, 4) * pulse * torch.tensor([0.0, 1.0, 0.0]),
    )
    delta = m * a * torch.where(u(0, 1) < 0.18, -0.5, 1.0)
    shade = pulse * u(-1, 1, 3)
    y = x.clone()
    y[..., :3] += shade - delta
    y[..., 9:12] += shade - delta
    y[..., 3:6] += shade * u(0.35, 1.1)
    y[..., 6:9] += shade * u(0.15, 1.2)
    return y


class Map(nn.Module):
    def __init__(self):
        super().__init__()
        self.frame = nn.Sequential(
            nn.Linear(80, 64), nn.LayerNorm(64), nn.SiLU(), nn.Linear(64, 32)
        )
        self.motion = nn.Sequential(
            nn.Linear(32 * 12, 128),
            nn.LayerNorm(128),
            nn.SiLU(),
            nn.Dropout(0.18),
            nn.Linear(128, 40),
        )
        self.head = nn.Linear(40, 5)

    def forward(self, x):
        z = self.frame(x)
        # Evolución y diferencia de los extremos. No requiere un tiempo candidato.
        stages = z[:, 2:].reshape(len(z), 9, 4, 32).mean(2)
        return self.head(
            self.motion(
                torch.cat(
                    [
                        z[:, :2].mean(1),
                        stages.flatten(1),
                        stages[:, -1] - stages[:, 0],
                        stages[:, -1] - stages[:, -3],
                    ],
                    1,
                )
            )
        )


def dataset(bank, n, gen):
    a, label, truth = bank

    def features(x):
        return torch.stack(
            [spatial(x)] + [spatial(interventions(x, gen)) for _ in range(n)]
        )

    fields = torch.cat([features(x) for x in a.split(192)], 1)
    local = truth[:, -4:, :13].mean(1)
    targets = torch.stack(
        [
            label[:, 0],
            label[:, 1],
            local[:, :5].mean(1),
            local[:, 5:].mean(1),
            truth[..., 13].amin(1),
        ],
        1,
    )
    return fields, targets


def objective(model, x, y):
    valid, event, cen, border, low = y.unbind(1)
    vote, c, b, l, scale = model(x).unbind(1)
    pairs = valid.reshape(-1, 6)
    v = vote.reshape(-1, 6)

    def mean(a, w=valid):
        return (a * w).sum() / w.sum().clamp_min(1.0)

    diff = v[:, [0, 2]] - v[:, [1, 3]]
    good = pairs[:, [0, 2]] * pairs[:, [1, 3]]
    noise = ((c - 10 * cen).abs() + (b - 10 * border).abs()) / 2
    # Dar más coste a una detención que imita la recuperación.
    prob = F.binary_cross_entropy_with_logits(vote, event, reduction="none")
    return (
        mean(prob * (1.6 - 0.6 * event))
        + 0.6 * mean(F.softplus(0.8 - diff), good)
        + 0.37
        * mean(
            noise
            + 0.6 * (l - 10 * low).abs()
            + 0.22 * (F.softplus(scale) - noise.detach()).abs()
        )
    )


def train():
    torch.manual_seed(768046)
    gen = torch.Generator().manual_seed(760121)
    data = prepare("cpu", HOME)
    a, y = dataset(data["entrena"], 5, gen)
    v, h = dataset(data["verifica"], 2, gen)
    model = Map()
    steps = 4200
    opt = torch.optim.AdamW(model.parameters(), lr=0.0015, weight_decay=0.022)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 0.0015, steps, pct_start=0.12)
    trace = []
    best = float("inf")
    for i in range(1, steps + 1):
        ix = torch.randint(0, len(y) // 6, (20, 1)) * 6 + torch.arange(6)
        k = torch.randint(0, len(a), (20, 1)).expand(-1, 6)
        opt.zero_grad(set_to_none=True)
        e = objective(model, a[k.flatten(), ix.flatten()], y[ix.flatten()])
        e.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        opt.step()
        sched.step()
        if i % 150 == 0:
            model.eval()
            with torch.inference_mode():
                val = torch.stack([objective(model, m, h) for m in v]).mean().item()
                if val < best:
                    selected = i
                    best = val
                    np.savez_compressed(
                        WEIGHTS, **{k: v.numpy() for k, v in model.state_dict().items()}
                    )
                trace.append(dict(step=i, loss=val))
                print(i, val, flush=True)
            model.train()
    save(
        HERE / "Mapa.json",
        dict(
            sha=sha(WEIGHTS),
            training=list(a.shape),
            validation=list(v.shape),
            selected=selected,
            trace=trace,
        ),
    )


@lru_cache
def trained():
    model = Map()
    assert sha(WEIGHTS) == json.loads((HERE / "Mapa.json").read_text())["sha"]
    with np.load(WEIGHTS, allow_pickle=False) as weights:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in weights.items()})
    return model.eval()


@torch.inference_mode()
def predict(x):
    return trained()(spatial(torch.from_numpy(x).float())).numpy()


if __name__ == "__main__":
    torch.set_num_threads(1)
    train()
