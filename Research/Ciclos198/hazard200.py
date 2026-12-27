"""Riesgo instantáneo compartido, sin índice de tiempo ni ventanas futuras."""

from pathlib import Path
from functools import lru_cache
import json
import torch
from torch import nn
from torch.nn import functional as F
import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos198"
AXIS = 0.5 + 0.25 * np.arange(38)


def history(v, n):
    return torch.cat([v[:, :1].expand(-1, n, -1), v], 1)[:, : v.shape[1]]


def features(x):
    # Logdensidad de tejido y dos referencias con pesos basados en su dispersión.
    a = x[:, :, :14].unflatten(-1, (2, 7))
    w = (0.03 + a[..., 3:6].abs().mean(-1, keepdim=True)).reciprocal()
    ref = (w * a[..., :3]).sum(2) / w.sum(2)
    p = x[:, :, 14:66].unflatten(-1, (13, 4))
    rgb = p[..., :3] - ref[:, :, None]
    grad = x[:, :, 66:].unflatten(-1, (13, 2)).norm(dim=-1)
    u = rgb[..., 1] - rgb[..., 0]
    # Limitar el impacto de reflejos locales y zonas de registro pobre.
    dev = (u - u.median(-1, keepdim=True).values).abs()
    q = (0.15 + p[..., 3].clamp(0, 1)) / (0.12 + dev + 4 * grad)
    q = q / q.sum(-1, keepdim=True)
    mean = (rgb * q[..., None]).sum(2)
    c = mean[..., 1] - mean[..., 0]
    noise = (q * dev).sum(-1)
    signal = torch.stack(
        [
            c,
            mean[..., 1] - mean[..., 2],
            mean.mean(-1),
            noise,
            (u[:, :, :5].mean(-1) - u[:, :, 5:].mean(-1)),
            grad.mean(-1) * 10,
            p[..., 3].mean(-1),
            ref[..., 1] - ref[..., 0],
            ref.mean(-1),
            (a[:, :, 0, :3] - a[:, :, 1, :3]).abs().mean(-1),
        ],
        -1,
    )
    peak = c.cummax(1).values.clamp(min=0.1)
    normalized = c / peak
    v = torch.cat([signal, normalized[..., None]], 2)
    slope = (v - history(v, 3)) / 0.75
    curve = slope - history(slope, 3)
    smooth = (v + history(v, 1) + history(v, 2)) / 3
    out = torch.cat(
        [v, v[:, :1].expand_as(v), smooth, slope, curve, (v - history(v, 6)) / 1.5], 2
    )
    return out.clamp(-8, 8)


class Hazard(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(66, 64),
            nn.SiLU(),
            nn.Dropout(0.08),
            nn.Linear(64, 32),
            nn.SiLU(),
            nn.Linear(32, 1),
        )
        self.register_buffer("mu", torch.zeros(66))
        self.register_buffer("sd", torch.ones(66))

    def forward(self, x):
        return self.net(((x - self.mu) / self.sd).clamp(-5, 5)).squeeze(-1) - 3.0


def probabilities(z):
    # Masa de primer cruce y supervivencia al final del periodo observado.
    survive = (-F.softplus(z)).cumsum(1)
    first = F.logsigmoid(z) + F.pad(survive[:, :-1], (1, 0))
    return torch.cat([first, survive[:, -1:]], 1).exp()


def target(y):
    times = torch.from_numpy(AXIS).float()
    real = (y[:, 0] > 0)[:, None]
    atRisk = (y[:, 1:2] > F.pad(times[:-1], (1, 0), value=-1)) | ~real
    event = atRisk & real & (y[:, 1:2] <= times)
    return event.float(), atRisk.float()


def nll(model, data):
    u, y, keep = data
    return (
        (F.binary_cross_entropy_with_logits(model(u), y, reduction="none") * keep)
        .sum(1)
        .mean()
    )


def train():
    torch.set_num_threads(1)
    torch.manual_seed(200026)
    with np.load(WORK / "banco201.npz") as f:

        def get(k):
            u = torch.from_numpy(f[k + "_x"]).float()
            return (
                torch.cat([features(x) for x in u.split(128)]),
                *target(torch.from_numpy(f[k + "_label"])),
            )

        samples = get("entrena")
        validation = get("verifica")
    model = Hazard()
    model.mu.copy_(samples[0].mean((0, 1)))
    model.sd.copy_(samples[0].std((0, 1)).clamp(min=0.02))
    opt = torch.optim.AdamW(model.parameters(), lr=0.002)
    best = np.inf
    trace = []
    for i in range(1, 2001):
        j = torch.randint(len(samples[0]), (96,))
        opt.zero_grad()
        value = nll(model, [k[j] for k in samples])
        value.backward()
        opt.step()
        if i % 100 == 0:
            model.eval()
            with torch.no_grad():
                test = nll(model, validation).item()
            trace.append([i, test])
            if test < best:
                best = test
                state = {k: v.numpy().copy() for k, v in model.state_dict().items()}
                chosen = i
            model.train()
            print(i, test, flush=True)
    np.savez(HERE / "Hazard.npz", **state)
    (HERE / "Hazard.json").write_text(
        json.dumps(dict(selected=chosen, history=trace), indent=1) + "\n"
    )


@lru_cache
def load():
    m = Hazard()
    with np.load(HERE / "Hazard.npz") as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
    return m.eval()


@torch.inference_mode()
def infer_hazard(x):
    u = torch.as_tensor(x, dtype=torch.float32)
    return torch.cat([probabilities(load()(features(v))) for v in u.split(128)]).numpy()


if __name__ == "__main__":
    train()
