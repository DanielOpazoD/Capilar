"""Evaluación por pareja a siete intensidades de contraste, sin escoger el mejor nivel."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from estres import HERE, forecast, individuos, read, require, sha
from referencia242 import network as prior

LEVELS = [1, 0.875, 0.75, 0.625, 0.5, 0.375, 0.25]


def input_level(original, k):
    z = original.clone()
    r = z[:, :, :14].unflatten(-1, (2, 7))[..., :3]
    p = z[:, :, 14:66].unflatten(-1, (13, 4))[..., :3]
    d = p - r.mean(2, keepdim=True)
    p += (k - 1) * (d - d.mean(-1, keepdim=True))
    return z


def predictions(w):
    # Misma toma evaluada por todas las redes sin aportar identidad, pareja ni nivel.
    z = individuos(w)[:, :, :39].reshape(len(w), 4, 2, 39).mean(2)
    old = []
    for i in (2, 3):
        label = torch.cat([prior(i)(d).softmax(1) for d in w.split(80)], 0)
        old.append(label.numpy().astype(float))
    return np.concatenate([np.mean(old, 0)[:, None, :], z], axis=1)


def transitions(good, base):
    return dict(added=int((good & ~base).sum()), removed=int((~good & base).sum()))


def assess(z, truth):
    k, n, h = z.shape
    p, t = forecast(z.reshape(k * n, h))
    p, t = p.reshape(k, n), t.reshape(k, n)
    m = len(truth)
    high = p[:, m:] > 0.90
    hit = abs(t[:, :m] - truth[None, :]) < 0.5
    successful = hit & (p[:, :m] > 0.90) & ~high
    drift = np.ptp(t[:, :m], axis=0)
    rows = []
    for j, level in enumerate(LEVELS):
        rows.append(
            dict(
                gain=level,
                controlHigh=int(high[j].sum()),
                hits=int(hit[j].sum()),
                joint=int(successful[j].sum()),
            )
        )
    return (
        dict(
            levels=rows,
            allHits=int(hit.all(0).sum()),
            allJoint=int(successful.all(0).sum()),
            anyControl=int(high.any(0).sum()),
            controlFlips=int((high[1:] != high[:-1]).sum()),
            driftMedian=float(np.median(drift)),
            drift90=float(np.quantile(drift, 0.90)),
        ),
        hit.all(0),
        high.any(0),
        successful.all(0),
    )


@torch.inference_mode()
def evaluate(bank):
    torch.set_num_threads(1)
    record = read(HERE / "Referencia.json")
    require(sha(bank) == record["input"], "Banco")
    cards = read(HERE / "Entrenamiento.json")
    require(
        [sha(HERE / f"pesos/{i}.npz") for i in range(8)]
        == [c["sha256"] for c in cards],
        "Pesos",
    )
    require(
        [sha(HERE.parents[1] / f"Ciclos240/nube/pesos/{i}.npz") for i in (2, 3)]
        == record["weights"],
        "Histórico",
    )
    with np.load(bank, allow_pickle=False) as f:
        x, y = f["verifica_x"], f["verifica_label"]
    pos = np.flatnonzero((y[:, 1] >= 6) & (y[:, 1] < 8) & (y[:, 2] >= 0))
    neg = y[pos, 2].astype(int)
    keep = y[neg, 4] > 0
    pos, neg = pos[keep], neg[keep]
    require(len(pos) == len(np.unique(neg)) == 288, "Parejas")
    original = torch.from_numpy(x[np.r_[pos, neg]])
    measured = np.stack([predictions(input_level(original, k)) for k in LEVELS])
    reports = []
    for i in range(5):
        row, acc, risks, joint = assess(measured[:, :, i], y[pos, 1])
        if i == 0:
            base = acc, risks, joint
        row.update(
            family=i - 1,
            hitsVs242=transitions(acc, base[0]),
            controlsVs242=transitions(risks, base[1]),
            jointVs242=transitions(joint, base[2]),
        )
        reports.append(row)
    return dict(
        input=record["input"],
        source=sha(Path(__file__)),
        weights=[c["sha256"] for c in cards],
        reference=record["weights"],
        pairs=len(pos),
        profiles=len(original),
        results=reports,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", type=Path, required=True)
    print(json.dumps(evaluate(parser.parse_args().banco), indent=2, allow_nan=False))
