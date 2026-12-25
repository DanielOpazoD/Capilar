"""T90 hipotético bajo continuación y decisión independiente de que se observó el cruce."""

import time

import torch
from torch import nn
from torch.nn import functional as F

NT = 39
D = 120
L = 237
H = 128
CHANNELS = D + 3 * 15 + 1


def past(x, k):
    return torch.cat([x[:, :1].expand(-1, k, -1), x[:, :-k]], dim=1)


def features(x, arm):
    assert x.shape[1:] == (NT, D)
    a = x.clone()
    if arm == 0:
        a[:, :, 42:47] = 0
        a[:, :, 60:63] = a[:, :, 39:42]
    if arm < 2:
        a[:, :, 63:] = 0
    else:
        # Las velocidades y la dispersión son pequeñas frente a la señal acumulada.
        for j in (63, 82, 101):
            a[:, :, j : j + 6] *= 3.0
            a[:, :, j + 8 : j + 17] *= 3.0
    zones = a[:, :, :36].reshape(len(a), NT, 9, 4)
    b = a[:, :, 60:63]
    delta = b[:, :, 2] - b[:, :, 1]
    rg = zones[:, :, :, 2] - zones[:, :, :, 1] - delta.unsqueeze(2)
    q = zones[:, :, :, 3]
    # Velocidad y curvatura en el espacio de contraste a escalas separadas.
    c = torch.cat([a[:, :, 36:39] - b, a[:, :, 48:51]], 2)
    axis = torch.arange(NT, device=x.device, dtype=x.dtype) / NT
    out = [a, axis[None, :, None].expand(len(a), -1, 1)]
    for lag in (2, 5, 12):
        out.extend(
            [(rg - past(rg, lag)) * torch.minimum(q, past(q, lag)), c - past(c, lag)]
        )
    h = torch.cat(out, dim=2).clip(-8, 8)
    assert h.shape[2] == CHANNELS
    return h


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.local = nn.Sequential(
            nn.Linear(CHANNELS, H), nn.SiLU(), nn.Linear(H, 96), nn.SiLU()
        )
        self.fast = nn.Conv1d(96, H // 2, 4)
        self.slow = nn.Conv1d(96, H // 2, 5, dilation=3)
        self.history = nn.GRU(H, H, batch_first=True)
        self.read = nn.Sequential(
            nn.Linear(H + 96, 96), nn.SiLU(), nn.Dropout(0.12), nn.Linear(96, 12)
        )

    def forward(self, x):
        u = self.local(x)
        v = u.transpose(1, 2)
        a = self.fast(F.pad(v, (3, 0)))
        b = self.slow(F.pad(v, (12, 0)))
        h, _ = self.history(F.silu(torch.cat([a, b], axis=1)).transpose(1, 2))
        return self.read(torch.cat([h, u], 2))


def loss(p, y, arm, paired):
    # La última columna de y es solo una etiqueta. Nunca se pasa al modelo.
    t = (torch.arange(NT, device=p.device) + 2.0) * 0.2
    event = y[:, 0:1].expand(-1, NT)
    goal = y[:, 1:2]
    pot = y[:, -1:]
    frac, hit, null, w, rate, due = y[:, 2:-1].reshape(-1, 6, NT).unbind(1)
    mu = p[:, :, 2] + 5
    err = mu - pot

    def bce(k, q):
        return F.binary_cross_entropy_with_logits(p[:, :, k], q, reduction="none")

    def huber(x, y, beta=0.25):
        return F.smooth_l1_loss(x, y, beta=beta, reduction="none")

    def quantile(k, level):
        a = pot - 5.0 - p[:, :, k]
        return torch.maximum(level * a, (level - 1) * a)

    diff = t[None] - pot
    # La pérdida de duración cuando queda mucho para llegar es pequeña.
    support = 0.18 + 0.82 * torch.sigmoid(2.0 * (diff + 1.4))
    observed = (
        (goal == 0).float() * event * (frac > 0.78).float() * (rate < 0.007).float()
    )
    time_loss = huber(mu, pot.expand_as(mu), 0.30)
    time_loss += 0.16 * (quantile(10, 0.1) + quantile(11, 0.9))
    time_loss += 0.24 * huber(F.softplus(p[:, :, 5]), err.detach().abs())
    val = (
        0.3 * bce(0, event) + bce(1, hit) + 0.40 * bce(4, due) + 0.70 * bce(9, observed)
    )
    val += event * (
        1.20 * time_loss * support + 5 * (p[:, :, 3].sigmoid() - frac).square()
    )
    val += event * (
        0.28 * huber(10 * rate, p[:, :, 6], 0.12)
        + 0.18 * huber(p[:, :, 7], ((1 - frac).clamp(0.002) / 0.1).log())
    )
    val += 0.65 * w * huber(p[:, :, 8], null, 0.12)
    if paired and arm == 3:
        odds = p[::2, :, 1] - p[1::2, :, 1]
        # El par aporta información solo después de la divergencia. Nada se compara en inferencia.
        both = event[1::2] * hit[::2] * (frac[::2] > frac[1::2] + 0.006).float()
        rank = F.softplus(0.60 - odds) * both
        val += 1.5 * rank.repeat_interleave(2, axis=0)
    emphasis = (t >= 1.6).float() * (1.0 + 1.25 * (t >= 4.0) + 1.3 * (t >= 6.0))
    return ((val * emphasis).sum(1) / emphasis.sum()).mean()


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    start = time.monotonic()
    torch.manual_seed(562500 + fold)
    x, y = data["entrena"]
    a, b = data["verifica"]
    assert len(x) % 9 == len(a) % 9 == 0 and batch % 2 == 0
    assert y.shape[1] == b.shape[1] == L
    u = features(x, arm)
    v = features(a, arm)
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.0011, weight_decay=0.025)
    best = float("inf")
    n = batch // 2
    for j in range(1, steps + 1):
        k = torch.randint(len(x) // 9, (n,), device=device) * 9 + torch.randint(
            3, (n,), device=device
        )
        l = torch.where(torch.rand(n, device=device) < 0.80, k + 3, k + 6)
        idx = torch.stack([k, l], 1).flatten()
        model.train()
        opt.zero_grad(set_to_none=True)
        cost = loss(model(u[idx]), y[idx], arm, True)
        cost.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if j % 60 == 0 or j == steps:
            model.eval()
            with torch.no_grad():
                score = float(loss(model(v), b, arm, False))
            if score < best:
                best = score
                chosen = j
                state = {
                    k: x.detach().cpu().numpy().copy()
                    for k, x in model.state_dict().items()
                }
            if j >= 180 and time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        arm=arm,
        fold=fold,
        batch=batch,
        steps=j,
        best=best,
        chosen=chosen,
        seconds=time.monotonic() - start,
    )
