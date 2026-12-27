"""Cuatro familias con la misma red. El brazo 2 aprende del contrafactual solo en la pérdida."""

import time
import torch
from torch import nn
from torch.nn import functional as F


def features(x, arm):
    assert x.ndim == 3 and x.shape[1:] == (101, 24) and arm in range(4)
    # Cortar por índice antes de toda estadística. Una toma jamás conoce sus vecinas.
    end = (4, 12, 20, 24)[arm]
    obs = F.pad(x[:, :, :end], (0, 24 - end))
    level = obs[:, :, [0, 7, 12, 20]]
    amp = (-level[:, :2].mean(1, keepdim=True)).clamp(0.22, 2.8)
    y = -level / amp

    def smooth(a, n):
        z = a.transpose(1, 2)
        return F.avg_pool1d(F.pad(z, (n - 1, 0), mode="replicate"), n, 1).transpose(
            1, 2
        )

    lag = smooth(y, 7)
    # Estimar el cambio multibanda que no sigue la dirección cromática inicial.
    r = obs[:, :, 8:11] - obs[:, :2, 8:11].mean(1, keepdim=True) * y[:, :, 1:2]
    signals = [
        obs,
        10 * obs[:, :, [3, 11, 14, 15, 16, 17, 18, 23]],
        y,
        lag,
        smooth(y, 18),
        8 * (y - lag),
        6 * (lag - 0.1),
        5 * r,
        8 * smooth(r, 8),
    ]
    t = torch.arange(101, device=x.device, dtype=x.dtype).view(1, -1, 1) / 80
    return torch.cat([*signals, t.expand(len(x), -1, -1)], 2).clamp(-6, 6)


def supervision(aux, obs):
    # Reconstruir el cambio de color y de intensidad al retirar el lóbulo especular.
    target = obs[:, :, 20:23] - torch.stack(
        [obs[:, :, 7], obs[:, :, 7] - obs[:, :, 8], obs[:, :, 10] - obs[:, :, 9] / 3], 2
    )
    return F.smooth_l1_loss(aux, target.clamp(-2, 2), beta=0.05)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(59, 112),
            nn.SiLU(),
            nn.Linear(112, 80),
            nn.SiLU(),
        )
        self.near = nn.Conv1d(80, 48, 5)
        self.far = nn.Conv1d(80, 48, 5, dilation=5)
        self.gru = nn.GRU(96, 96, batch_first=True)
        self.traj = nn.Linear(96, 1)
        self.diffuse = nn.Linear(96, 3)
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
        return self.classify(feat), self.traj(z).squeeze(-1), self.diffuse(z)


def loss(out, y):
    p, seq, _ = out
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
    torch.manual_seed(591800 + fold)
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
        out = net(xx[ids])
        z = loss(out, y[ids])
        if arm == 2:
            z = z + 2 * supervision(out[2], x[ids])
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
