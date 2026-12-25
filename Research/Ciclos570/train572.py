"""Recuperación en una toma aislada. Mismo modelo, cuatro subconjuntos de observaciones."""

import time
import torch
from torch import nn
from torch.nn import functional as F

COLUMNS = (20, 40, 46, 60)
LENGTH = 81


def features(x, arm):
    assert x.shape[1:] == (LENGTH, 60)
    a = x.clone()
    a[:, :, COLUMNS[arm] :] = 0
    difs = []
    for lag in (2, 9):
        shift = torch.cat([a[:, :1].expand(-1, lag, -1), a[:, :-lag]], 1)
        difs.append((a - shift) * 2.0)
    t = torch.arange(LENGTH, dtype=x.dtype, device=x.device).view(1, -1, 1) / 80.0
    return torch.cat([a, *difs, t.expand(len(a), -1, 1)], -1).clamp(-5, 5)


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(181, 112), nn.SiLU(), nn.Linear(112, 80), nn.SiLU()
        )
        self.quick = nn.Conv1d(80, 48, 5)
        self.slow = nn.Conv1d(80, 48, 5, dilation=4)
        self.gru = nn.GRU(96, 96, batch_first=True)
        self.level = nn.Linear(96, 1)
        self.final = nn.Sequential(
            nn.Linear(96 * 3 + 80, 128), nn.SiLU(), nn.Dropout(0.08), nn.Linear(128, 11)
        )

    def forward(self, x):
        h = self.encode(x)
        q = h.transpose(1, 2)
        context = torch.cat(
            [self.quick(F.pad(q, (4, 0))), self.slow(F.pad(q, (16, 0)))], 1
        )
        o, _ = self.gru(F.silu(context).transpose(1, 2))
        f = torch.cat([o[:, -1], o[:, -8:].mean(1), o.mean(1), h[:, 0]], 1)
        return self.final(f), self.level(o).squeeze(-1)


def loss(p, y):
    f, trajectory = p
    valid = y[:, 0]
    size = valid.sum().clamp_min(1.0)
    true = y[:, 1]
    level = y[:, 2:]
    duration = 5 + f[:, 8]
    error = F.smooth_l1_loss(duration, true, beta=0.21, reduction="none")
    uncertainty = F.smooth_l1_loss(
        F.softplus(f[:, 9]),
        (duration - true).abs().detach(),
        beta=0.2,
        reduction="none",
    )
    timing = ((error + 0.35 * uncertainty) * valid).sum() / size
    # Se muestrean bloques completos de ocho observaciones en el orden documentado.
    label = torch.arange(len(f), device=f.device) % 8
    classification = F.cross_entropy(f[:, :8], label)
    enough = F.binary_cross_entropy_with_logits(f[:, 10], valid)
    estimated = trajectory.sigmoid()
    near = ((level - 0.9).abs() < 0.12).float()
    trace = ((estimated - level).square() * (1 + 3 * near)).mean()
    # Penalizar puntuaciones en las detenciones aun cuando el tiempo potencial sea verosímil.
    scores = f[:, 10].reshape(-1, 8)
    rank = F.softplus(0.85 + scores[:, 1:] - scores[:, :1]).mean()
    return classification + 1.8 * enough + 0.32 * rank + timing + 6 * trace


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(572800 + fold)
    start = time.monotonic()
    x, y = data["entrena"]
    v, b = data["verifica"]
    assert len(x) % 8 == len(v) % 8 == batch % 8 == 0 and y.shape[1] == b.shape[1] == 83
    assert (y[::8, 0] == 1).all() and y[:, 0].sum() == len(x) // 8
    xx = features(x, arm)
    vv = features(v, arm)
    net = Model().to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=0.0012, weight_decay=0.016)
    best = float("inf")
    chosen = 0
    offsets = torch.arange(8, device=device)
    for j in range(1, steps + 1):
        ids = (
            8 * torch.randint(len(x) // 8, (batch // 8, 1), device=device) + offsets
        ).flatten()
        net.train()
        opt.zero_grad(set_to_none=True)
        z = loss(net(xx[ids]), y[ids])
        z.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        if j % 80 == 0 or j == steps:
            net.eval()
            with torch.no_grad():
                score = float(loss(net(vv), b))
            if score < best:
                best = score
                chosen = j
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in net.state_dict().items()
                }
            if j >= 240 and time.monotonic() - start > limit:
                break
    assert chosen > 0
    return state, dict(
        index=index, arm=arm, fold=fold, batch=batch, steps=j, best=best, chosen=chosen
    )
