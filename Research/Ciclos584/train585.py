"""Ablaciones de RGB, una fuente extra y dos fuentes. Sin acceso a otras tomas."""

import time

import torch
from torch import nn
from torch.nn import functional as F


def features(x, arm):
    assert x.ndim == 3 and x.shape[1:] == (101, 12) and arm in range(4)
    # No se comparte ninguna normalización entre tomas ni se observa el número del ensayo.
    gate = x.new_tensor([1.0, float(arm >= 1), float(arm >= 2)]).view(1, 1, 3)
    q = x[:, :, 9:12] * gate
    a = x[:, :, :3] * q
    amp = a[:, 0:1, 0:1].clamp(0.01, 0.10)
    y = a / amp
    u = torch.cat([30 * a, y, 200 * x[:, :, 3:6] * q, 220 * x[:, :, 6:9] * q, q], 2)

    def smooth(y, n):
        z = y.transpose(1, 2)
        return F.avg_pool1d(F.pad(z, (n - 1, 0), mode="replicate"), n, 1).transpose(
            1, 2
        )

    vec = [u, smooth(y, 5), smooth(y, 12)]
    for lag in (3, 10):
        vec.append(3 * (y - torch.cat([y[:, :1].expand(-1, lag, -1), y[:, :-lag]], 1)))
    if arm == 3:
        den = a[:, :2].mean(1, keepdim=True).clamp(0.01, 0.1)
        w = a / den
        r = torch.cat([y[:, :, 1:] - y[:, :, :1], y[:, :, 1:2] - y[:, :, 2:3]], 2)
        vec.extend([4 * r, 10 * smooth(r, 8), w, 6 * (smooth(w, 8) - 0.10)])
    t = torch.arange(101, device=x.device, dtype=x.dtype).view(1, -1, 1) / 80
    return torch.cat([*vec, t.expand(len(x), -1, -1)], 2).clamp(-6, 6)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(40 if arm == 3 else 28, 112),
            nn.SiLU(),
            nn.Linear(112, 80),
            nn.SiLU(),
        )
        self.near = nn.Conv1d(80, 48, 5)
        self.far = nn.Conv1d(80, 48, 5, dilation=5)
        self.gru = nn.GRU(96, 96, batch_first=True)
        self.traj = nn.Linear(96, 1)
        self.classify = nn.Sequential(
            nn.Linear(96 * 4 + 80, 144), nn.SiLU(), nn.Dropout(0.09), nn.Linear(144, 11)
        )

    def forward(self, x):
        h = self.encode(x)
        r = h.transpose(1, 2)
        conv = torch.cat([self.near(F.pad(r, (4, 0))), self.far(F.pad(r, (20, 0)))], 1)
        z, _ = self.gru(F.silu(conv).transpose(1, 2))
        # Observación del último instante elegible y del último instante disponible separados.
        feat = torch.cat([z[:, 80], z[:, -1], z[:, -8:].mean(1), z.mean(1), h[:, 0]], 1)
        return self.classify(feat), self.traj(z).squeeze(-1)


def loss(out, y):
    p, seq = out
    label = torch.arange(len(y), device=p.device) % 8
    positive = y[:, 0]
    true = y[:, 1]
    aim = y[:, 2 : 2 + seq.size(1)]
    error = 5 + p[:, 8] - true
    loc = F.smooth_l1_loss(error, torch.zeros_like(true), beta=0.18, reduction="none")
    scale = F.smooth_l1_loss(
        F.softplus(p[:, 9]), error.abs().detach(), beta=0.12, reduction="none"
    )
    clock = ((loc + 0.35 * scale) * positive).sum() / positive.sum().clamp_min(1.0)
    cls = F.cross_entropy(p[:, :8], label)
    event = F.binary_cross_entropy_with_logits(p[:, 10], positive)
    odds = p[:, 10].reshape(-1, 8)
    rank = F.softplus(0.8 + odds[:, 1:] - odds[:, :1]).mean()
    deviation = seq.sigmoid() - aim
    path = (deviation.square() * (1 + 4 * ((aim - 0.90).abs() < 0.08))).mean()
    return cls + 1.6 * event + 0.25 * rank + clock + 5 * path


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(585800 + fold)
    start = time.monotonic()
    x, y = data["entrena"]
    v, b = data["verifica"]
    assert (
        len(x) % 8 == len(v) % 8 == batch % 8 == 0 and y.shape[1] == b.shape[1] == 103
    )
    assert (y[::8, 0] == 1).all() and y[:, 0].sum() == len(x) // 8
    xx = features(x, arm)
    vv = features(v, arm)
    net = Model(arm).to(device)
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
        if j % 120 == 0 or j == steps:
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
    return state, {
        "index": index,
        "arm": arm,
        "fold": fold,
        "batch": batch,
        "steps": j,
        "best": best,
        "chosen": chosen,
    }
