"""Puente de desarrollo para los bancos históricos sin metadatos de simulación en las decisiones."""

from pathlib import Path
import numpy as np
from datos174 import ROOT as BASE, BUILD, read, write, tracked, profiles, labels
from inferencia174 import load
from reloj178 import clocks, design, decide, summary as modes, stack

ROOT = Path(__file__).resolve().parent
W = BUILD / "ciclos180"
DEV = (149, 155, 161, 167)


def baseline(h, g, d):
    policy = read(BASE / "Politica.json")
    a = design(h, g, d, policy["cal"])
    take, when, diag = decide(a, policy["clock"])
    a.update(take=take, t178=when, h=h, g=g)
    return a


def views(x):
    cells = x[:, :, :169].reshape(len(x), 38, 13, 13)
    value = cells[:, :, :, :3]
    refs = x[:, :, 169:172] * 0.5 + x[:, :, 176:179] * 0.5
    signal = value - refs[:, :, None, :]
    chrom = signal[..., 1] - signal[..., 0]
    pulse = chrom[:, :3].mean(1)
    end = chrom[:, -5:].mean(1)
    center = pulse[:, :5].mean(1)
    mag = np.sqrt((pulse**2).mean(1))
    coherence = (pulse * end).sum(1) / (pulse**2).sum(1).clip(0.01)
    motion = cells[:, :, :, 4:7].mean((1, 2))
    return np.column_stack(
        [
            mag,
            center,
            coherence,
            end.std(1),
            end.mean(1),
            chrom[:, -6:].std(1).mean(1),
            motion,
            cells[:, -6:, :, 7].mean((1, 2)),
            cells[:, :, :, 3].mean((1, 2)),
            refs[:, -5:].std(1),
            abs(refs[:, -5:].mean(1)).max(1),
        ]
    )


def build(k, robust=True):
    rows = tracked(profiles(k)[0])
    d = load(k)
    a = baseline(*clocks(rows), d)
    ids = [r["key"] for r in rows]
    with np.load(W / f"celdas{k}.npz") as f:
        assert ids == f["keys"].tolist()
        a["signal"] = views(f["x"])
    if robust:
        with np.load(W / f"robusto{k}.npz") as f:
            assert ids == f["keys"].tolist()
            a.update(clean=(f["red"] + f["fisica"]) * 0.5)
    return a, labels(rows)[1], rows


def prepare(robust=True):
    blocks = []
    truth = []
    group = []
    rows = []
    for k in DEV:
        a, t, r = build(k, robust)
        blocks.append(a)
        truth.append(t)
        group.extend([k] * len(t))
        rows += r
    return stack(blocks), np.concatenate(truth), np.asarray(group), rows


def subset(d, i):
    return {k: v[i] for k, v in d.items()}
