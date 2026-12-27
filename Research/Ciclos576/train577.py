"""Relojes pareados de 8 y 10 s. Las etiquetas y los gemelos nunca entran a la inferencia."""

import time

import torch
from torch import nn
from torch.nn import functional as F


def features(x, arm):
    assert x.ndim == 3 and x.size(2) == 60 and arm in range(4)
    length = 81 if arm % 2 == 0 else 101
    assert x.size(1) >= length
    a = x[:, :length]
    if arm >= 2:
        # Mezcla continua entre el campo plano observado y su corrección inercial.
        # Se desactiva al no ganar poder explicativo en el reposo.
        gate = (
            a[:, :, 48]
            * (1 - a[:, :, 51] / (a[:, :, 50] + 0.002)).clamp(0, 1)
            * a[:, :, 49].div(0.018).clamp(0, 1)
        ).unsqueeze(-1)
        corrected = a[:, :, 32:35] - a[:, :, 52:55] * gate
        normal = corrected / corrected[:, :1].abs().clamp_min(0.18)
        d = -normal[:, :, 0:1]
        g = normal[:, :, 2:3]
        ref = a[:, :1, 26:27].abs().clamp_min(0.18)
        # Gradiente residual al retirar un campo de color fijo que simplemente se atenúa.
        grad = a[:, :, 29:31] - d * a[:, :1, 29:31]
        rest = a[:, :, 0:13] - d * a[:, :1, 0:13]
        scatter = rest.std(-1, keepdim=True) / ref
        extra = torch.cat(
            [
                gate,
                normal,
                (d - 0.1) * 8,
                (g - 0.1) * 8,
                (g - d) * 6,
                grad * 8,
                scatter * 4,
                a[:, :, 38:39] * 10,
                a[:, :, 59:60] * 10,
            ],
            2,
        )
        a = torch.cat([a, extra], -1)
    diffs = []
    for lag in (2, 10):
        prev = torch.cat([a[:, :1].expand(-1, lag, -1), a[:, :-lag]], 1)
        diffs.append(2 * (a - prev))
    t = torch.arange(length, dtype=a.dtype, device=a.device).view(1, -1, 1) / 80
    return torch.cat([a, *diffs, t.expand(len(a), -1, -1)], 2).clamp(-5, 5)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(217 if arm >= 2 else 181, 112),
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
    torch.manual_seed(577800 + fold)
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
