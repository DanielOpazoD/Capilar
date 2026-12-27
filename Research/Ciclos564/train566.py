"""Entrenamiento causal de tiempo, avance residual y evidencia de cruce por toma aislada."""

import time

import torch
from torch import nn
from torch.nn import functional as F

NT = 39
D = 196
N_BINS = 45
WIDTH = D + 1 + 3 * 19
H = 128


def past(x, lag):
    return torch.cat([x[:, :1].expand(-1, lag, -1), x[:, :-lag]], 1)


def features(x, arm):
    assert x.shape[1:] == (NT, D) and arm in range(4)
    a = x.clone()
    if arm == 0:
        a[:, :, 120:] = 0
    # Contraste de cada zona respecto de la falange. El modelo testigo
    # tiene acceso a las nueve zonas anteriores y a las referencias de luz.
    zone = a[:, :, 120:159].reshape(-1, NT, 13, 3)[:, :, :, 0]
    basis = a[:, :, 36:39] - a[:, :, 60:63]
    tensor = torch.cat([zone, basis, a[:, :, 172:175]], 2)
    for j in (63, 82, 101):
        a[:, :, j : j + 6] *= 3
        a[:, :, j + 8 : j + 17] *= 3
    a[:, :, 184:] *= 4
    clock = torch.arange(NT, device=x.device, dtype=x.dtype) / NT
    parts = [a, clock[None, :, None].expand(len(x), -1, 1)]
    for lag, scale in [(1, 5.0), (3, 3.0), (8, 1.5)]:
        parts.append(scale * (tensor - past(tensor, lag)))
    return torch.cat(parts, 2).clip(-8, 8)


def times(device):
    return 0.6 + 0.2 * torch.arange(N_BINS, device=device)


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(WIDTH, 144), nn.SiLU(), nn.Linear(144, 96), nn.SiLU()
        )
        self.fast = nn.Conv1d(96, 64, 4)
        self.slow = nn.Conv1d(96, 64, 5, dilation=3)
        self.history = nn.GRU(H, H, batch_first=True)
        self.decoder = nn.Sequential(
            nn.Linear(H + 96, H), nn.SiLU(), nn.Dropout(0.12), nn.Linear(H, 10 + N_BINS)
        )

    def forward(self, x):
        h = self.encode(x)
        q = h.transpose(1, 2)
        x1 = self.fast(F.pad(q, (3, 0)))
        x2 = self.slow(F.pad(q, (12, 0)))
        v, _ = self.history(F.silu(torch.cat([x1, x2], 1)).transpose(1, 2))
        return self.decoder(torch.cat([v, h], 2))


def loss(p, y, arm, paired):
    # Los objetivos y el orden de los pares se usan únicamente en el coste.
    t = (torch.arange(NT, device=p.device) + 2.0) * 0.2
    event = y[:, 0:1].expand(-1, NT)
    goal = y[:, 1:2]
    potential = y[:, -1:]
    frac, hit, drift, valid, speed, due = y[:, 2:-1].reshape(-1, 6, NT).unbind(1)

    def bce(k, ref):
        return F.binary_cross_entropy_with_logits(p[:, :, k], ref, reduction="none")

    def huber(x, y, beta=0.25):
        return F.smooth_l1_loss(x, y, beta=beta, reduction="none")

    # Una distribución temporal permite detectar alternativas de tiempos incompatibles.
    grid = times(p.device)
    soft = F.softmax(-0.5 * ((grid[None] - potential) / 0.21) ** 2, -1)
    distribution = -(soft[:, None] * F.log_softmax(p[:, :, 10:], -1)).sum(2)
    forecast = p[:, :, 2] + 5
    residual = (forecast - potential).abs()
    timing = huber(forecast, potential.expand_as(forecast), 0.25)
    timing += 0.38 * distribution + 0.27 * huber(
        F.softplus(p[:, :, 5]), residual.detach()
    )
    # Escalas finas. Para una pausa sin evidencia de avance no se enseña cruce.
    stall = ((goal == 0) & (frac > 0.72) & (speed < 0.008)).float() * event
    relative = (frac - 0.9).clamp(-0.12, 0.1) * 20
    strength = 0.1 + 0.9 * torch.sigmoid((t[None] - potential + 1.2) * 2)
    v = (
        0.4 * bce(0, event)
        + 1.2 * bce(1, hit)
        + 0.6 * bce(4, due)
        + 0.8 * bce(9, stall)
    )
    v += event * (
        strength * timing
        + 5 * (p[:, :, 3].sigmoid() - frac).square()
        + 0.55 * huber(20 * speed, p[:, :, 6], 0.14)
        + 0.65 * huber(p[:, :, 7], relative, 0.14)
    )
    v += 0.68 * valid * huber(p[:, :, 8], drift, 0.12)
    if paired and arm >= 2:
        # Una trayectoria y su control a la vez. Si todavía coinciden,
        # penalizar diferencias en sus respuestas. Separar solo tras el cruce.
        pair = event[1::2]
        gap = frac[::2] - frac[1::2]
        margin = p[::2, :, 1] - p[1::2, :, 1]
        delta = p[::2, :, 7] - p[1::2, :, 7]
        split = hit[::2] * (gap > 0.003).float()
        ranking = F.softplus(0.65 - margin) * split
        symmetry = (gap.abs() < 1e-5).float() * margin.square().clamp(max=4.0)
        comparison = huber(delta, (gap * 20).clamp(-1.8, 1.8), 0.15)
        v += pair.repeat_interleave(2, 0) * (
            1.4 * ranking + 0.09 * symmetry + 0.50 * comparison
        ).repeat_interleave(2, 0)
    weights = (t >= 1.8).float() * (1.0 + (t >= 4).float() + 1.7 * (t >= 6).float())
    return ((v * weights).sum(1) / weights.sum()).mean()


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    start = time.monotonic()
    torch.manual_seed(566801 + fold)
    x, y = data["entrena"]
    a, b = data["verifica"]
    assert (
        len(x) % 9 == len(a) % 9 == 0
        and batch % 2 == 0
        and y.shape[1] == b.shape[1] == 237
    )
    u, v = features(x, arm), features(a, arm)
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.00115, weight_decay=0.022)
    best = float("inf")
    n = batch // 2
    for j in range(1, steps + 1):
        i = torch.randint(len(x) // 9, (n,), device=device) * 9
        crf = torch.randint(3, (n,), device=device)
        if arm == 3:
            crf = torch.where(torch.rand(n, device=device) < 0.68, 0, crf)
        first = i + crf
        second = torch.where(torch.rand(n, device=device) < 0.81, first + 3, first + 6)
        idx = torch.stack([first, second], 1).flatten()
        model.train()
        opt.zero_grad(set_to_none=True)
        cost = loss(model(u[idx]), y[idx], arm, True)
        cost.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if j % 60 == 0 or j == steps:
            model.eval()
            with torch.inference_mode():
                score = float(loss(model(v), b, arm, False))
            if score < best:
                best = score
                chosen = j
                state = {
                    key: h.detach().cpu().numpy().copy()
                    for key, h in model.state_dict().items()
                }
            if j >= 240 and time.monotonic() - start > limit:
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
