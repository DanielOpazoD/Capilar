"""Aprende una regla visual compartida por todos los instantes de entrenamiento."""

import json

import numpy as np
import torch
from scipy.stats import rankdata
from torch import nn

from observador441 import FILE, GRID, HERE, estimate, features, output, score

Z = HERE.parents[1] / "build/ciclos438"
Z6 = Z.parent / "ciclos432"
BANKS = (400, 406, 412, 418, 424, 430)


class Shared(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.layers = nn.ModuleList(
            [
                nn.Linear(*q)
                for q in ((d, 40), (40, 20), (60, 20), (40, 18), (18, 1), (20, 1))
            ]
        )

    def forward(self, z):
        f = nn.functional.silu
        a, b, c, d, e, k = self.layers
        h = f(b(f(a(z))))
        summary = torch.cat((h.mean(1), h.amax(1), h[:, -3:].mean(1)), 1)
        g = f(c(summary))
        local = e(f(d(torch.cat((h, g[:, None, :].expand_as(h)), 2))))
        return k(g).ravel(), local[:, :, 0]


def train(x, t, steps=650):
    torch.manual_seed(441)
    mu = x.mean(axis=(0, 1), dtype=float).astype("f")
    sigma = x.std(axis=(0, 1), dtype=float).clip(0.001).astype("f")
    z = torch.from_numpy(((x - mu) / sigma).clip(-5, 5))
    truth = torch.tensor(t, dtype=torch.float32)
    idx = torch.tensor(GRID, dtype=torch.float32)
    yes = (truth > 0).float()
    after = (idx[None, :] >= truth[:, None]).float()
    net = Shared(x.shape[-1])
    opt = torch.optim.AdamW(net.parameters(), lr=0.003, weight_decay=0.015)
    for _ in range(steps):
        i = torch.randint(len(t), (96,))
        y1, y2 = net(z[i] + torch.randn_like(z[i]) * 0.035)
        ce = nn.functional.binary_cross_entropy_with_logits
        local = ce(y2, after[i], reduction="none")
        loss = ce(y1, yes[i]) + (yes[i] * local.mean(1)).mean() * 3.5
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    p = {"mu": mu, "sigma": sigma}
    for i, layer in enumerate(net.layers):
        p[f"W{i}"] = layer.weight.detach().numpy()
        p[f"b{i}"] = layer.bias.detach().numpy()
    return p


def load():
    a = np.load(Z6 / "screen.npy", mmap_mode="r")
    with (Z6 / "dev.jsonl").open() as f:
        labels = [json.loads(line)[:4] for line in f]
    t = np.array([r[0] or 0 for r in labels])
    valid = np.array([bool(r[1]["valid"]) for r in labels])
    assert len(t) == len(a) == 5760 and np.array_equal(
        valid, np.any(a[:, :, 36:49] != 0, axis=(1, 2))
    )
    z = np.concatenate([features(a[i : i + 240]) for i in range(0, len(t), 240)])
    return z, t, valid


def report(t, v, p):
    good = (t > 0) & v
    bad = (t <= 0) & v
    y = good[v].astype(int)
    pred = p[v, 0]
    auc = (rankdata(pred) @ y - y.sum() * (y.sum() + 1) / 2) / good.sum() / bad.sum()
    m = p[:, 1] > 0
    slow = good & (t >= 6) & (t < 8)

    def time(mask):
        d = p[:, 1][mask & m] - t[mask & m]
        return [
            int(mask.sum()),
            len(d),
            float(np.abs(d).mean()) if len(d) else None,
            int((np.abs(d) < 0.5).sum()),
        ]

    return {
        "auc": float(auc),
        "brier": float(np.mean((pred - y) ** 2)),
        "times": time(good),
        "slow": time(slow),
        "seven": time(slow & (t >= 7)),
        "long": time(good & (t >= 8)),
        "cutoffs": {
            str(h): [int(((p[:, 0] >= h) & bad).sum()), time(slow & (p[:, 0] >= h))]
            for h in [0.5, 0.75, 0.9, 0.95, 0.98]
        },
    }


def run():
    torch.set_num_threads(1)
    x, t, valid = load()
    bank = np.repeat(BANKS, 960)
    p = np.zeros((len(t), 3))
    results = {}
    for n in BANKS:
        mask = (bank != n) & valid
        test = bank == n
        w = train(x[mask], t[mask])
        p[test] = estimate(score(x[test], w))
        results[n] = report(t, valid & test, p)
        print(n, results[n]["auc"], results[n]["slow"], flush=True)
    w = train(x[valid], t[valid])
    np.savez(FILE, **w)
    with (Z / "observador441.jsonl").open("w") as f:
        for row in output(p, valid):
            f.write(json.dumps(row, allow_nan=False) + "\n")
    results["all"] = report(t, valid, p)
    print(results["all"], flush=True)
    (HERE / "Observador441.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
