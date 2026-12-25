"""Factorial 2×2 con inicialización idéntica por semilla desde el lector pasivo de Capilar 594."""

import time

import torch
from torch import nn
from torch.nn import functional as F


def features(x, arm):
    assert x.ndim == 3 and x.shape[1:] == (101, 32) and arm in range(4)
    # Cortar por índice antes de toda estadística. Una toma jamás conoce sus vecinas.
    end = 20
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
    base = torch.cat([*signals, t.expand(len(x), -1, -1)], 2).clamp(-6, 6)
    if arm < 2:
        return base
    spatial = x[:, :, 20:] * x.new_tensor([2, 6, 8, 8, 8, 8, 8, 8, 6, 6, 3, 3])
    return torch.cat([base, spatial.clamp(-6, 6)], 2)


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Linear(59 if arm < 2 else 71, 112),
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


def restore(net, flat):
    # Mismos pesos de 594 al inicio. Las doce nuevas entradas parten con efecto nulo.
    j = 0
    with torch.no_grad():
        for k, w in sorted(net.state_dict().items()):
            if k == "encode.0.weight":
                w.zero_()
                w = w[:, :59]
            n = w.numel()
            w.copy_(flat[j : j + n].reshape(w.shape))
            j += n
    assert j == flat.numel()


def distillation(out, y):
    p, seq, aux = out
    path = y[:, 103:204]
    support, accepted, t, sigma, veto = y[:, 204:209].unbind(1)
    # Preferir señales informativas. La abstención no impone una clase negativa.
    quality = (1 - veto) * (0.25 + 0.75 * accepted)
    soft = F.binary_cross_entropy_with_logits(
        p[:, 10] / 1.25, support, reduction="none"
    )
    delta = F.smooth_l1_loss(5 + p[:, 8], t, beta=0.18, reduction="none")
    reliable = accepted * torch.exp(-3 * sigma)
    timing = (reliable * delta).sum() / reliable.sum().clamp_min(1.0)
    # El perfil latente del profesor se destila en cada instante de la trayectoria.
    imitation = (seq.sigmoid() - path).square()
    pathloss = (imitation * (1 + 3 * ((path - 0.90).abs() < 0.08))).mean()
    # Cabeza auxiliar de fiabilidad, separada del reloj de la red.
    hints = torch.stack([support, accepted, veto], 1)
    hint = F.binary_cross_entropy_with_logits(aux[:, -1, :], hints)
    return 0.8 * (soft * quality).mean() + 0.48 * timing + 4 * pathloss + 0.32 * hint


def train(index, data, device, steps, batch, limit):
    arm, fold = divmod(index, 4)
    torch.manual_seed(597100 + fold)
    start = time.monotonic()
    x, y = data["entrena"]
    v, b = data["verifica"]
    assert (
        len(x) % 8 == len(v) % 8 == batch % 8 == 0 and y.shape[1] == b.shape[1] == 209
    )
    assert (y[::8, 0] == 1).all() and y[:, 0].sum() == len(x) // 8
    xx = features(x, arm)
    vv = features(v, arm)
    net = Model(arm).to(device)
    restore(net, data["initial"][fold])
    # Sincronizar muestreo y dropout tras crear las capas de dimensiones diferentes.
    torch.manual_seed(597600 + fold)
    opt = torch.optim.AdamW(net.parameters(), lr=0.00062, weight_decay=0.012)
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
        targets = y[ids]
        z = loss(out, targets[:, :103])
        if arm % 2:
            z = z + distillation(out, targets)
        z.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        if j % 120 == 0 or j == steps:
            net.eval()
            with torch.no_grad():
                score = float(loss(net(vv), b[:, :103]))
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
