"""Auditoría secundaria tras el cierre. Sin devolución de datos a la política."""

import numpy as np
import torch, sys
from campo108 import ROOT, CACHE, read, write, profiles, truth
from motor108 import fixed, inference, predict
from motor import observations
from evidencia108 import AXIS, sigmoid, aligned
from prefijos108 import inspect


def causal(nets, x):
    # Todos los horizontes, todas las redes y salidas. Sustituir por una toma ajena.
    take = x[:: max(1, len(x) // 4)][:4]
    u = np.repeat(take, 37, axis=0)
    stop = np.tile(np.arange(1, 38), len(take))
    mask = np.arange(38)[None, :] < stop[:, None]
    alt = np.where(mask[:, :, None], u, np.roll(u, 37, axis=0))
    diff = []
    for full, other in zip(predict(nets, u), predict(nets, alt)):
        d = abs(other - full).swapaxes(1, 2)
        diff.append(float(d[mask].max()))
    assert max(diff) < 1e-4, diff
    return diff


def export(k):
    dest = ROOT / f"r{k}"
    read(dest / "Pares.json")
    model = k if k < 113 else read(dest / "Cierre.json")["champion"]
    if model == 85:
        model = 111
    nets, p, module = fixed(model)
    rows, x, v, prior = profiles(k)
    rr = [r for r in rows if r["idx"] is not None]
    a = observations(rows, x, v, prior)
    out = inference(module, nets, a)
    z, d, c, t, unc, h = out[:6]
    raw = sigmoid(z)
    prob = raw.mean(1)
    lo, hi = np.percentile(raw, [10, 90], axis=1)
    debt = d.mean(1)
    new = read(dest / "Lecturas.json")
    ledger = {r["key"]: r for r in new}

    def compact(q):
        return np.round(q.astype(float), 5).tolist()

    curves = {}
    for r in rr:
        i = r["idx"]
        curves[r["key"]] = dict(
            p=compact(prob[i]), lo=compact(lo[i]), hi=compact(hi[i]), d=compact(debt[i])
        )
    write(dest / "Curvas.json", dict(model=model, times=AXIS.tolist(), curves=curves))
    gt, g = truth(k, rr)
    score = np.array([r["T"] or -1 for r in rr])
    ref = score + np.array([r["start"] - r["onset"] for r in rr])
    state = (score[:, None] > 0) & (ref[:, None] <= AXIS)
    mae = 16 * abs(np.median(c, 1) - g).mean(2)
    idx = {(r["seed"], r["slot"]): r["idx"] for r in rr}
    i, j = np.array(
        [(e, idx[s, 9]) for (s, u), e in idx.items() if u == 3 and (s, 9) in idx]
    ).T

    def emitted(r, key):
        b = ledger[r["key"]][key]
        return b["t90"] + b["onset"] - r["onset"] if b else -1.0

    times = np.array([emitted(r, "event") for r in rr])
    old = np.array([emitted(r, "base") for r in rr])
    early = aligned(prob, times)
    later = (prob[:, -1] > 0.5) & (early < 0.5)
    fp = score < 0
    report = dict(
        model=model,
        profiles=len(x),
        prefixMaxAbs=causal(nets, x),
        extractor=inspect(k)["summary"],
        colorMAE=float(mae.mean()),
        activeMAE=float(mae[gt > 0.1].mean()),
        brier=float(((prob - state) ** 2).mean()),
        brierLast=float(((prob[:, -1] - state[:, -1]) ** 2).mean()),
        driftPairs=len(i),
        newAboveHalf=int(((prob[i, -1] <= 0.5) & (prob[j, -1] > 0.5)).sum()),
        meanTintEffect=float((prob[j, -1] - prob[i, -1]).mean()),
        positiveFinalVote=int(((prob[:, -1] > 0.5) & ~fp).sum()),
        falseFinalVote=int(((prob[:, -1] > 0.5) & fp).sum()),
        lateEvidence=int((later & (times > 0)).sum()),
        newLateEvidence=int((later & (times > 0) & (old < 0)).sum()),
        eight=dict(
            total=sum(bool(r["T"] and r["T"] >= 8) for r in new),
            base=int(((score >= 8) & (old > 0)).sum()),
            event=int(((score >= 8) & (times > 0)).sum()),
        ),
        added=int(((times > 0) & (old < 0)).sum()),
        veto=int(((times < 0) & (old > 0)).sum()),
        corrected=int(((times > 0) & (old > 0) & (abs(times - old) > 1e-6)).sum()),
    )
    write(dest / "Temporal.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    export(int(sys.argv[1]))
