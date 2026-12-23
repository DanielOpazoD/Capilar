"""Red temporal de laboratorio. Cuatro tareas con reloj condicionado a recuperación."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from tejido343 import GRID


class Block(nn.Module):
    def __init__(self, c, d):
        super().__init__()
        self.path = nn.Sequential(
            nn.Conv1d(c, c, 3, dilation=d, padding=d),
            nn.SiLU(),
            nn.Dropout1d(0.10),
            nn.Conv1d(c, c, 1),
        )

    def forward(self, x):
        return x + self.path(x)


class Net(nn.Module):
    def __init__(self, channels=33, width=32):
        super().__init__()
        self.register_buffer("mu", torch.zeros(1, 1, channels))
        self.register_buffer("scale", torch.ones(1, 1, channels))
        self.register_buffer(
            "position", torch.tensor(GRID, dtype=torch.float32)[None, None] / 5 - 1
        )
        self.encode = nn.Sequential(
            nn.Conv1d(channels + 1, width, 1),
            nn.SiLU(),
            *(Block(width, d) for d in [1, 2, 4, 8, 4]),
        )
        self.decoder = nn.Conv1d(width, 3, 1)
        self.head = nn.Sequential(
            nn.Linear(width * 3, 32), nn.SiLU(), nn.Dropout(0.12), nn.Linear(32, 1)
        )

    def normalize(self, x):
        self.mu.copy_(x.mean((0, 1), keepdim=True))
        self.scale.copy_(x.std((0, 1), keepdim=True).clamp(min=0.025))

    def forward(self, x):
        y = ((x - self.mu) / self.scale).clamp(-5, 5).transpose(1, 2)
        h = self.encode(torch.cat([y, self.position.expand(len(x), 1, -1)], 1))
        d, o, early = self.decoder(h).unbind(1)
        state = self.head(
            torch.cat([h.mean(2), h[:, :, -7:].mean(2), h[:, :, :6].mean(2)], 1)
        )[:, 0]
        # Integral de P(T > t | cruce) en las ventanas de la película.
        clock = 0.375 + 0.25 * early.sigmoid().sum(1)
        return {"d": d, "o": o, "early": early, "state": state, "clock": clock}


def loss(z, data, paired=True):
    valid = data["valid"]
    reached = data["truth"] > 0
    active = valid & reached
    tissue = valid & (reached | data["stop"])

    def mean(a, mask):
        return (a * mask).sum() / mask.sum().clamp(min=1)

    def smooth(a, b):
        return F.smooth_l1_loss(a, b, beta=0.1, reduction="none")

    latent = (data["deficit"].clamp(0, 1) * 15).log1p() / np.log(16)
    shape = mean(smooth(z["d"], latent).mean(1), valid)
    optics = mean(smooth(z["o"], data["ideal"] / 15).mean(1), valid)
    grid = torch.tensor(GRID, dtype=torch.float32, device=valid.device)
    target = torch.sigmoid((data["truth"][:, None] - grid) / 0.16)
    cdf = F.binary_cross_entropy_with_logits(z["early"], target, reduction="none")
    clock = mean(smooth(z["clock"], data["truth"]), active) + mean(cdf.mean(1), active)
    event = F.binary_cross_entropy_with_logits(
        z["state"], reached.float(), reduction="none"
    )
    evidence = mean(event, tissue) + 0.22 * mean(event, valid & ~tissue)
    total = clock + 0.58 * evidence + 1.1 * shape + 0.7 * optics
    if paired:
        # Bloques fijos por mano [activa variable, activa base, parada variable, parada base, nula].
        v = valid.view(-1, 5)
        u = z["state"].view(-1, 5)
        t = z["clock"].view(-1, 5)
        consistent = mean(abs(t[:, 0] - t[:, 1]), v[:, 0] & v[:, 1])
        align = mean(abs(u[:, [0, 2]] - u[:, [1, 3]]), v[:, [0, 2]] & v[:, [1, 3]])
        rank = mean(F.softplus(u[:, 2:4] - u[:, :2]), v[:, 2:4] & v[:, :2])
        total = total + 0.21 * consistent + 0.10 * align + 0.32 * rank
    return total


def store(path, net):
    with path.open("wb") as f:
        np.savez_compressed(
            f, **{k: v.detach().cpu().numpy() for k, v in net.state_dict().items()}
        )


def restore(path):
    net = Net()
    with np.load(path, allow_pickle=False) as d:
        net.load_state_dict({k: torch.from_numpy(d[k]) for k in d.files})
    return net.eval()


@torch.inference_mode()
def infer(models, x):
    t = torch.as_tensor(x, dtype=torch.float32)
    z = [net(t) for net in models]
    predictions = {k: torch.stack([r[k] for r in z]).numpy() for k in z[0]}
    out = {
        "t": predictions["clock"].mean(0),
        "disp": predictions["clock"].std(0),
        "score": predictions["state"].mean(0),
        "latent": (np.exp(predictions["d"].mean(0).clip(0, 1) * np.log(16)) - 1) / 15,
        "optical": predictions["o"].mean(0) * 15,
    }
    return out
