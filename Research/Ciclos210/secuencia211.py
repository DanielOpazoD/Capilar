"""Estimar en cada cierre qué ventana anterior contiene el cruce, o si falta evidencia."""

from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from hazard200 import features, AXIS
from rutas210 import ROOT, T, write


class Decoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("mu", torch.zeros(66))
        self.register_buffer("sd", torch.ones(66))
        self.embed = nn.Sequential(nn.Linear(66, 48), nn.SiLU())
        self.rnn = nn.GRU(48, 56, batch_first=True)
        self.norm = nn.LayerNorm(56)
        self.evidence = nn.Linear(56, 1)
        self.key = nn.Linear(56, 24)
        self.query = nn.Linear(56, 24)
        self.when = nn.Linear(56, 1)
        self.register_buffer(
            "mask", torch.triu(torch.ones(38, 38, dtype=torch.bool), diagonal=1)
        )

    def forward(self, x):
        n = x.size(1)
        h = self.norm(self.rnn(self.embed(((x - self.mu) / self.sd).clamp(-5, 5)))[0])
        # La consulta de cada cierre puede corregir retrospectivamente una fecha anterior.
        match = self.query(h) @ self.key(h).transpose(1, 2) / 24**0.5
        score = (match + self.when(h).transpose(1, 2)).masked_fill(
            self.mask[:n, :n], -1e5
        )
        return self.evidence(h).squeeze(-1), score


def loss(m, x, y):
    gate, date = m(x)
    observed = (y[:, :1] > 0) & (torch.tensor(AXIS, dtype=y.dtype) >= y[:, 1:2])
    idx = (38 - observed.sum(-1)).clamp(max=37)
    target = idx[:, None].expand_as(observed)
    point = F.cross_entropy(date.transpose(1, 2), target, reduction="none")
    return (
        F.binary_cross_entropy_with_logits(gate, observed.float())
        + (point * observed).sum() / observed.numel()
    )


def train():
    torch.set_num_threads(1)
    torch.manual_seed(211704)
    with np.load(T / "banco213.npz") as z:

        def inputs(k):
            x = torch.from_numpy(z[k + "_x"]).float()
            return torch.cat(
                [features(block) for block in x.split(128)]
            ), torch.from_numpy(z[k + "_label"]).float()

        x, y = inputs("entrena")
        validation = inputs("verifica")
    m = Decoder()
    m.mu.copy_(x.mean((0, 1)))
    m.sd.copy_(x.std((0, 1)).clamp(min=0.015))
    optim = torch.optim.AdamW(m.parameters(), lr=0.0015)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optim, 0.002, total_steps=2000, pct_start=0.12
    )
    best = float("inf")
    log = []
    for step in range(1, 2001):
        idx = torch.randint(len(x), (80,))
        optim.zero_grad(set_to_none=True)
        score = loss(m, x[idx], y[idx])
        score.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        optim.step()
        schedule.step()
        if step % 100 == 0:
            with torch.no_grad():
                value = float(loss(m, *validation))
            log.append([step, value])
            if value < best:
                best = value
                at = step
                state = {k: v.numpy().copy() for k, v in m.state_dict().items()}
            print(step, value, flush=True)
    np.savez(ROOT / "Secuencia.npz", **state)
    write(ROOT / "Secuencia.json", dict(selected=at, loss=best, history=log))


@lru_cache
def load():
    m = Decoder()
    with np.load(ROOT / "Secuencia.npz") as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
    return m.eval()


@torch.inference_mode()
def predict(x):
    outputs = []
    for block in torch.as_tensor(x, dtype=torch.float32).split(96):
        s, date = load()(features(block))
        p = date.softmax(-1)
        w = torch.tensor(AXIS, dtype=s.dtype)[: s.size(1)] - 0.125
        center = p @ w
        width = ((p * (w - center[:, :, None]).square()).sum(-1)).sqrt()
        hit = (p * ((w - center[:, :, None]).abs() < 0.5)).sum(-1)
        outputs.append(torch.stack([s, center, width, hit], 2).numpy())
    return np.concatenate(outputs).astype(float)


if __name__ == "__main__":
    train()
