"""Diagnósticos posteriores al cierre. Las referencias de simulación son solo para evaluar."""

import json
import numpy as np
import torch
from banco83 import HOME, HERE
from evaluar83 import save
from rasgos83 import curves, weighted
from red83 import differential
from sellar83 import verify


def mean(x):
    return float(np.mean(x)) if np.size(x) else None


def summary(errors, scales):
    out = {}
    bins = np.quantile(scales, [0.25, 0.75])
    for label, idx in [
        ("todas", scales >= 0),
        ("inferior", scales <= bins[0]),
        ("superior", scales >= bins[1]),
    ]:
        out[label] = dict(
            n=int(idx.sum()),
            error=mean(errors[idx]),
            scale=mean(scales[idx]),
            within=mean(errors[idx] <= scales[idx]),
        )
    return out


def optical():
    rows = json.loads((HERE / "Lecturas.json").read_text())
    with np.load(HOME / "referencia.npz") as f:
        truth = dict(zip(f["keys"].astype(str), f["d"], strict=True))
    with np.load(HOME / "Lecturas.npz") as f:
        x, out, light = f["x"], f["out"], f["light"]
    rgb = differential(torch.from_numpy(x).float()).numpy()
    avail = {r["idx"]: r for r in rows if r["idx"] is not None}
    assert set(avail) == set(range(len(x)))
    profiles = [avail[i] for i in range(len(x))]
    true = np.stack([truth[r["key"]] for r in profiles])
    recent, b, t, halt, d, u = curves(out)
    target = np.array([(r["T"] or -1) + r["start"] - r["onset"] for r in profiles])
    result = {}
    for i, name in enumerate(["binary", "optical", "rivals", "joint", "ensemble"]):
        pick = slice(3 * i, 3 * i + 3) if i < 4 else slice(None)
        phase = b[:, pick].mean(1)
        c = weighted(recent[:, pick].mean(1), phase, t[:, pick].mean(1))
        positive = target > 0
        z = target[:, None]
        passed = positive[:, None] & ((np.arange(38) * 0.25 + 0.625) >= z)
        result[name] = dict(
            brier=mean((phase - passed) ** 2),
            maxOnControls=mean(c[~positive, 0]),
            dateMAE=mean(abs(c[positive, 1] - target[positive])),
            dateSlow=mean(abs(c[target >= 6, 1] - target[target >= 6])),
            dateHit=mean(abs(c[positive, 1] - target[positive]) < 0.50),
        )
    hands = {}
    for r in rows:
        hands.setdefault(r["seed"], {})[r["slot"]] = r["idx"]
    ref = [
        (a, h[4])
        for h in hands.values()
        for k, a in h.items()
        if k not in (4, 8, 9) and a is not None and h[4] is not None
    ]
    idx, ctrl = np.array(ref).T
    default = abs(rgb[ctrl])
    rest = abs(light[idx, :, :, :3] - rgb[ctrl])
    report = dict(
        families=result,
        profiles=len(profiles),
        color=dict(
            pairs=len(idx),
            fixed=mean(default),
            estimated=mean(rest),
            uncertainty=summary(rest.mean((2, 3)), light[idx, :, :, 3].mean(2)),
        ),
    )
    artifact = {}
    for k in (8, 9):
        a, j = np.array(
            [
                (h[k], h[3])
                for h in hands.values()
                if h[k] is not None and h[3] is not None
            ]
        ).T
        shift = rgb[a] - rgb[j]
        err = shift - (light[a, :, :, 4:] - light[j, :, :, 4:])
        strongest = abs(shift).mean((2, 3)).argmax(1)
        peak = (np.arange(len(a)), strongest)
        artifact[str(k)] = dict(
            pairs=len(a),
            raw=mean(abs(shift)),
            residual=mean(abs(err)),
            peakRaw=mean(abs(shift[peak])),
            peakResidual=mean(abs(err[peak])),
            deficitShift=mean(abs(d[a].mean(1) - d[j].mean(1))),
        )
    report["artifact"] = artifact
    predicted = d.mean(1)
    scale = u.mean(1)
    report["deficit"] = summary(abs(predicted - true), scale)
    mask = (true > 0.075) & (true < 0.125)
    report["near90"] = summary(abs(predicted - true)[mask], scale[mask])
    report["near90"]["sideCorrect"] = mean(
        (predicted[mask] <= 0.10) == (true[mask] <= 0.10)
    )
    save("Optica", report)


if __name__ == "__main__":
    verify()
    optical()
