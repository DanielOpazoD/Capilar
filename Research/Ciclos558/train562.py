"""Modelo temporal para contrastar referencias ópticas sin mirar el final de la grabación."""

import time

import torch
from torch import nn
from torch.nn import functional as F

NT = 39
D = 60
L = 236
CHANNELS = D + 4 + 3 * 16 + 1


def previous(x, k):
    return torch.cat([x[:, :1].expand(-1, k, -1), x[:, :-k]], 1)


def features(x, arm):
    assert x.shape[1:] == (NT, D)
    # En los dos primeros brazos se oculta una familia entera de referencias.
    a = x.clone()
    if arm == 0:
        a[:, :, 42:47] = 0.0
    if arm == 1:
        a[:, :, 39:42] = 0.0
        a[:, :, 47] = 0.0
    if arm == 0:
        drift = a[:, :, 39:42]
    elif arm == 1:
        drift = a[:, :, 42:45]
    else:
        weight = a[:, :, 45:46]
        drift = weight * a[:, :, 42:45] + (1 - weight) * a[:, :, 39:42]
    zones = a[:, :, :36].reshape(len(a), NT, 9, 4)
    hue = (
        zones[:, :, :, 2]
        - zones[:, :, :, 1]
        - (drift[:, :, 2] - drift[:, :, 1]).unsqueeze(-1)
    )
    signal = a[:, :, 36:39] - drift
    rg = signal[:, :, 2:3] - signal[:, :, 1:2]
    control = (a[:, :, 41:42] - a[:, :, 40:41]) - (a[:, :, 44:45] - a[:, :, 43:44])
    summary = torch.cat([signal, rg], 2)
    deriv = torch.cat([summary, control, a[:, :, 48:50]], 2)
    rows = [a, summary]
    for k in (2, 5, 10):
        motion = (hue - previous(hue, k)) * torch.minimum(
            zones[:, :, :, 3], previous(zones[:, :, :, 3], k)
        )
        rows.extend([motion, deriv - previous(deriv, k)])
    axis = torch.arange(NT, device=x.device, dtype=x.dtype) / NT
    rows.append(axis[None, :, None].expand(len(x), -1, 1))
    out = torch.cat(rows, 2)
    assert out.shape[-1] == CHANNELS
    return out.clip(-8, 8) * x[:, :, -1:]


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.spatial = nn.Sequential(
            nn.Linear(CHANNELS, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU()
        )
        self.near = nn.Conv1d(64, 48, 4)
        self.slow = nn.Conv1d(64, 48, 5, dilation=3)
        self.memory = nn.GRU(96, 96, batch_first=True)
        self.read = nn.Sequential(
            nn.Linear(96 + 64, 80), nn.SiLU(), nn.Dropout(0.14), nn.Linear(80, 9)
        )

    def forward(self, x):
        y = self.spatial(x)
        h = y.transpose(1, 2)
        a = self.near(F.pad(h, (3, 0)))
        b = self.slow(F.pad(h, (12, 0)))
        m, _ = self.memory(F.silu(torch.cat([a, b], 1)).transpose(1, 2))
        return self.read(torch.cat([m, y], 2))


def warp(x, y, arm, mag):
    # Interpolar desde 0,6 s. La observación previa y el fotograma de anclaje no cambian.
    n = len(y)
    ratio = mag[:, None]
    k = torch.arange(NT, device=x.device, dtype=x.dtype)[None]
    idx = torch.where(k > 1, 1.0 + (k - 1.0) * ratio, k)
    j = idx.long().clamp(0, NT - 1)
    i = torch.arange(n, device=x.device)[:, None]

    def stretch(a):
        return torch.lerp(
            a[i, j], a[i, (j + 1).clamp(max=NT - 1)], (idx - j)[:, :, None].clamp(0, 1)
        )

    z = stretch(x)
    lab = stretch(y[:, 2:].view(n, 6, NT).transpose(1, 2))
    t = torch.where(y[:, 1] > 0, 0.6 + (y[:, 1] - 0.6) / mag, 0.0)
    lab[:, :, 1] = (lab[:, :, 1] >= 0.50).float()
    lab[:, :, 4] = lab[:, :, 0] - previous(lab[:, :, :1], 4).squeeze(-1)
    lab[:, :, 5] = previous(lab[:, :, 1:2], 2).squeeze(-1)
    valid = (idx <= NT - 1 + 0.00001).float()
    z[:, :, -1] = valid
    if arm >= 2:
        # Ganancia común de cámara, con distinta amplitud por canal y sin cambiar el tejido latente.
        noise = 0.39 * torch.randn((n, 1, 3), device=x.device)
        rate = 0.06 + 0.18 * torch.rand((n, 1, 1), device=x.device)
        drift = noise * (1 - torch.exp(-(k - 1)[:, :, None] * rate))
        z[:, :, :36].view(n, NT, 9, 4)[:, :, :, :3] += drift[:, :, None, :]
        z[:, :, 36:39] += drift
        z[:, :, 39:42] += drift
        z[:, :, 42:45] += drift * (z[:, :, 45:46] > 0)
        z[:, :, 48] += drift[:, :, 2] - drift[:, :, 1]
        z[:, :, 49] += drift[:, :, 0] - drift[:, :, 1]
        z[:, :, 50] += drift[:, :, 1] * (4 / 22)
        lab[:, :, 2] += drift[:, :, 2] - drift[:, :, 1]
    out = torch.cat([y[:, :1], t[:, None], lab.transpose(1, 2).flatten(1)], 1)
    return z * valid[:, :, None], out


def loss(p, x, y, arm, paired):
    axis = (torch.arange(NT, device=x.device) + 2.0) * 0.20
    event = y[:, :1].expand(-1, NT)
    goal = y[:, 1:2].expand(-1, NT)
    frac, hit, null, weight, rate, due = y[:, 2:].view(-1, 6, NT).unbind(1)
    valid = x[:, :, 59] * (axis[None] >= 1.4)

    def ce(k, t):
        return F.binary_cross_entropy_with_logits(p[:, :, k], t, reduction="none")

    def huber(a, b, beta=0.25):
        return F.smooth_l1_loss(a, b, beta=beta, reduction="none")

    # Regresión de tiempo solo a partir del cruce real.
    mu = p[:, :, 2] + 4.0
    err = mu - goal
    val = ce(0, event) * 0.22 + ce(1, hit) + hit * 1.55 * huber(mu, goal, 0.25)
    val = val + event * 5.0 * (p[:, :, 3].sigmoid() - frac).square() + 0.33 * ce(4, due)
    val = val + 0.32 * hit * huber(F.softplus(p[:, :, 5]), err.detach().abs())
    val = val + 0.20 * event * huber(p[:, :, 6], rate * 10.0, 0.17)
    val = val + 0.14 * event * huber(
        p[:, :, 7], ((1.0 - frac).clamp(0.002) / 0.1).log()
    )
    if arm >= 2:
        val = val + 0.62 * weight * huber(p[:, :, 8], null, 0.12)
    if paired and arm == 3:
        margin = p[::2, :, 1] - p[1::2, :, 1]
        rank = F.softplus(0.35 - margin) * hit[::2] * valid[1::2]
        val = val + 0.80 * rank.repeat_interleave(2, 0)
    emphasis = valid * (1.0 + 1.2 * (axis >= 5.0) + 0.8 * (axis >= 7.0))
    return ((val * emphasis).sum(1) / emphasis.sum(1).clamp_min(1.0)).mean()


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    start = time.monotonic()
    torch.manual_seed(562000 + fold)
    x, y = data["entrena"]
    a, b = data["verifica"]
    assert x.shape[0] % 9 == 0 and len(a) % 9 == 0 and y.shape[1] == b.shape[1] == L
    assert batch % 2 == 0
    a = features(a, arm)
    pos = torch.arange(len(x) // 9, device=device) * 9
    medium = pos[(y[pos, 1] >= 2.4) & (y[pos, 1] <= 6.4)]
    slow = pos[(y[pos, 1] > 6.4)]
    model = Model().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.00135, weight_decay=0.015)
    best = float("inf")
    for j in range(1, steps + 1):

        def draw(ix, n):
            return ix[torch.randint(len(ix), (n,), device=device)]

        n = batch // 2
        u = torch.cat(
            [draw(pos, n // 3), draw(medium, n // 3), draw(slow, n - 2 * (n // 3))]
        )
        u += torch.randint(3, (n,), device=device)
        v = torch.where(torch.rand(n, device=device) < 0.84, u + 3, u + 6)
        idx = torch.stack([u, v], 1).flatten()
        # Una misma transformación de tiempo en cada pareja.
        scale = torch.where(
            torch.rand(n, device=device) < 0.32,
            1.0,
            0.65 + 0.98 * torch.rand(n, device=device),
        )
        xx, yy = warp(x[idx], y[idx], arm, scale.repeat_interleave(2))
        z = features(xx, arm)
        opt.zero_grad(set_to_none=True)
        model.train()
        cost = loss(model(z), z, yy, arm, True)
        cost.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if j % 60 == 0 or j == steps:
            model.eval()
            with torch.no_grad():
                score = float(loss(model(a), a, b, 0, False))
            if score < best:
                chosen = j
                best = score
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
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
