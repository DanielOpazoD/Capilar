"""Rama causal a ritmo nativo. Se estima déficit y tiempo transcurrido desde T90."""
from functools import lru_cache
from pathlib import Path
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from banco37 import ROOT
from datos36 import TRAIN
from causal36 import features, ROOT as PREVIOUS, AXIS
from reloj37 import warp

SEEDS = (37217, 37229)
LAGS = (2, 6, 16, 32, 52)
DIM = 64  # características espaciales simultáneas antes de la máscara y del reloj de 36


class Left(nn.Module):
    def __init__(self, channels, lag):
        super().__init__()
        self.left = 4*lag
        self.norm = nn.LayerNorm(channels)
        self.layer = nn.Sequential(nn.Conv1d(channels, channels, 5, dilation=lag),
                                   nn.SiLU(), nn.Conv1d(channels, channels, 1))

    def forward(self, x, m):
        v = self.norm(x.transpose(1, 2)).transpose(1, 2)*m
        return (x + self.layer(F.pad(v, (self.left, 0))))*m


class Past(nn.Module):
    def __init__(self):
        super().__init__()
        h = 48
        self.mix = nn.Linear(DIM*(1+len(LAGS))+len(LAGS), h)
        self.layers = nn.ModuleList(Left(h, lag) for lag in (1, 2, 4, 8, 16, 4, 1))
        self.head = nn.Sequential(nn.LayerNorm(h), nn.Linear(h, 48), nn.SiLU(), nn.Linear(48, 4))

    def forward(self, z, m):
        # El mismo instante y sus diferencias con observaciones anteriores.
        # Los canales no contienen el segundo ni la duración del archivo.
        parts = [z]
        for k in LAGS:
            ok = F.pad(m[:, :-k], (k, 0))[:, :, None]
            delta = F.pad(z[:, k:]-z[:, :-k], (0, 0, k, 0))
            parts += [(delta*ok*4.).clamp(-6., 6.), ok]
        x = self.mix(torch.cat(parts, 2)).transpose(1, 2)*m[:, None]
        for layer in self.layers:
            x = layer(x, m[:, None])
        v = self.head(x.transpose(1, 2))
        return v[:, :, 0], v[:, :, 1], F.logsigmoid(v[:, :, 2]), F.softplus(v[:, :, 3])


def loss(out, t, d, m, axis):
    signal, phase, debt, delay = out
    dt = axis[None]-t[:, None]
    seen = m*(axis[None] >= 1.05)
    ok = seen*(t[:, None] > 0.)
    after = ok*(dt >= 0.)
    def mean(x, w):
        return (x*w).sum()/w.sum().clamp_min(1.)
    def bce(x, y):
        return F.binary_cross_entropy_with_logits(x, y.float(), reduction='none')
    def hub(a, b):
        return F.smooth_l1_loss(a, b, reduction='none', beta=.32)
    present = mean(bce(signal, (t[:, None] > 0.).expand_as(signal)), seen)
    crossing = bce(phase, (dt/.21).sigmoid())
    optical = hub(debt, d.clamp(.0025, 1.).log())
    state = mean(crossing+.80*optical, ok*(.32+1.65*torch.exp(-.5*(dt/1.4)**2)))
    regression = mean(hub(delay, dt), after*(1.+1.6*(dt < 4.)))
    estimate = axis[None]-delay
    stability = mean(hub(estimate[:, 15:], estimate[:, :-15]), after[:, 15:]*after[:, :-15])
    return present+state+.85*regression+.30*stability


def data(dev):
    parts = []
    for name in TRAIN:
        with np.load(PREVIOUS/'historia'/(name+'.npz')) as f:
            z = f['z']
            assert z.shape[-1] == DIM*4+2
            parts.append([z[:, :, :DIM].copy(), f['m'], f['t'], f['d']])
    z, m, t, d = [np.concatenate(v).astype('f') for v in zip(*parts)]
    del parts
    visible = z[m>0]
    mu = visible.mean(0, dtype=float).astype('f')
    sd = visible.std(0, dtype=float).astype('f').clip(.002)
    z = ((z-mu)/sd).clip(-6., 6.)*m[:, :, None]
    return [torch.tensor(a, device=dev) for a in (z,m,t,d)], torch.tensor(mu), torch.tensor(sd)


def train(arrays, mu, sd, seed, dev, epochs=29):
    dest = ROOT/'pesos'/f'pasado-{seed}.pt'
    if dest.exists():
        return
    z, m, t, d = arrays
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    net = Past().to(dev)
    axis = torch.tensor(AXIS, device=dev)
    opt = torch.optim.AdamW(net.parameters(), lr=.003, weight_decay=.015)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=.0001)
    start = time.monotonic()
    for e in range(epochs):
        order = rng.permutation(len(t))
        for i in range(0, len(t), 192):
            j = torch.as_tensor(order[i:i+192], device=dev)
            factors = rng.uniform(.78, 1.52, len(j))
            factors[rng.random(len(j)) < .43] = 1.
            s = torch.tensor(factors, dtype=torch.float32, device=dev)
            val, mask = warp(torch.cat([z[j], d[j, :, None]], 2), m[j], s, axis)
            a = val[:, :, :-1]
            # Perturbación constante por canal en el tiempo, sin simular pulsos independientes.
            a = a*(1.+.025*torch.randn_like(a[:, :1])) + .012*torch.randn_like(a[:, :1])
            opt.zero_grad(set_to_none=True)
            v = loss(net(a*mask[:, :, None], mask), t[j]*s, val[:, :, -1], mask, axis)
            v.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 2.)
            opt.step()
        schedule.step()
        if e%5 == 0 or e == epochs-1:
            print(seed, e+1, round(float(v.detach()),4), round(time.monotonic()-start,1), flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed, mu=mu, sd=sd, state=net.cpu().state_dict()), dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


@lru_cache(2)
def network(seed):
    w = torch.load(ROOT/'pesos'/f'pasado-{seed}.pt', map_location='cpu', weights_only=True)
    net = Past()
    net.load_state_dict(w['state'])
    return net.eval(), w['mu'], w['sd']


if __name__ == '__main__':
    torch.set_num_threads(2)
    (ROOT/'pesos').mkdir(parents=True, exist_ok=True)
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    prepared = data(device)
    for s in SEEDS:
        train(*prepared, s, device)
