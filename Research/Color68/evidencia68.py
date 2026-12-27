"""Indicadores de la recuperación estimados sin conocer el objetivo ni el instante de retirada real."""

import sys

import numpy as np
from banco67 import ROOT as OLD
from relevo67 import read
from trayectoria67 import clock

from banco68 import HERE, ROOT, TEST, save, sha
from combinar68 import FILE, fill, profile
from inferir68 import groups, weights
from referencia68 import HISTORY

SHIFTS = (0.0, -0.20, -0.10, 0.10, 0.20)


def build(t, start, vis, xy, pix, rest, delta, d, noise, q, legacy, bias=0.0):
    # Mismo origen físico que 67, ventanas relativas a la retirada inferida.
    if start < 0:
        return None
    origin = float(start + bias)
    ts = t - origin
    final = int(np.searchsorted(ts, 9.45))
    if final >= len(t) or (ts < -2.15).sum() < 3 or ts[final] > 9.83:
        return None
    n = final + 1
    ts = ts[:n]
    q = q[:, :n]
    old = legacy[:, :n]
    obs = ts >= 0.60
    late = ts >= 8.85
    early = (ts >= 0.68) & (ts < 1.45)
    mid = (ts >= 4.5) & (ts < 5.5)
    prev = (ts >= 6.5) & (ts < 7.5)
    near = (ts >= 7.6) & (ts < 8.55)
    if min(w.sum() for w in (early, late, prev, near)) < 2:
        return None
    tail = q[:, late]
    a = tail[:, :, 1].mean(1)
    b = (ts[None, late] - tail[:, :, 2]).mean(1)
    raw = np.r_[a, b]
    prior = np.r_[old[:, late, 2].mean(1), (ts[None, late] - old[:, late, 4]).mean(1)]
    estimate = np.median(raw)
    before = np.median(prior)
    # Describir cuánto queda de la firma RGB de las trece zonas. El reposo no fija un cruce.
    v = delta[:, :n]
    sig = v.mean(0)[..., 1:]
    m = sig[early].mean(0)
    norm = max(float(np.sum(m * m)), 1.0)
    proj = np.sum(sig * m, axis=(1, 2)) / norm
    per = np.sum(sig * m, axis=-1) / np.maximum(np.sum(m * m, -1), 1.0)
    base = (pix[:n, :13, 1:] - rest[None, :13, 1:]).mean((1, 2))
    last = proj[late].mean()
    dif = per[prev].mean(0) - per[late].mean(0)
    # Inspección del blanco y el ruido sin recurrir al atlas real.
    moves = np.linalg.norm(np.diff(xy[:n][obs], axis=0), axis=-1)
    points = vis[:n][obs].mean(1)
    residual = d[:, :n].mean(2)
    prob = tail[:, :, 0].mean(1)

    def fall(x):
        return float(x[:, prev].mean() - x[:, late].mean())

    values = dict(
        start=origin,
        at=t[final],
        t=estimate,
        old=before,
        range=np.ptp(raw),
        spread=raw.std(),
        diff=estimate - before,
        disagree=a.mean() - b.mean(),
        priorStd=prior.std(),
        p=prob.mean(),
        minimum=prob.min(),
        peak=prob.max(),
        previous=old[:, late, 1].mean(),
        present=tail[:, :, 4].mean(),
        minimumPrevious=old[:, late, 1].min(),
        remain=tail[:, :, 3].mean(),
        oldRemain=old[:, late, 3].mean(),
        lag=tail[:, :, 2].mean(),
        end=last,
        early=m.mean(),
        middle=proj[mid].mean(),
        fall=proj[prev].mean() - last,
        recent=proj[near].mean() - last,
        agree=(dif > 0.0).mean(),
        quiet=proj[late].std(),
        spatial=per[late].mean(0).std(),
        error=noise[:, :n][:, late].mean(),
        local=residual[:, late].mean(),
        localFall=fall(residual),
        localMin=residual[:, late].mean(1).min(),
        scatter=residual[:, late].mean(1).std(),
        rawEnd=base[late].mean(),
        vis=points.min(),
        jump=moves.max(),
        travel=moves.mean(),
        clip=(pix[:n, :13][late] > 251).mean(),
    )
    if not np.isfinite(list(values.values())).all():
        raise ValueError("Indicadores no finitos")
    out = {k: float(v) for k, v in values.items()}
    feat = profile(ts, pix[:n], rest, v.mean(0), residual, q, old, noise[:, :n])
    out["features"] = np.r_[feat, np.array([v for k, v in out.items() if k not in ("start", "at")])]
    return out


def inputs(p, z, q, t):
    return (
        t,
        float(p["start"]),
        p["visible"],
        p["xy"],
        p["pix"],
        p["rest"],
        z["delta"],
        z["d"],
        z["noise"],
        z["q"],
        q,
    )


def extract(name):
    tag = dict(
        models=weights(),
        fusion=sha(FILE),
        formula=sha(HERE / "combinar68.py"),
        evidence=sha(HERE / "evidencia68.py"),
    )
    dst = ROOT / f"{name}-evidencia.json"
    if dst.exists():
        frozen = read(dst)
        if tag == frozen["tag"]:
            return frozen["trials"]
    assert read(ROOT / f"color/{name}.json")["files"] == tag["models"]
    meta = read(ROOT / f"{name}.json")
    trials = []
    buffer = []
    for r, args in examples(name, meta):
        votes = [build(*args, shift) for shift in SHIFTS] if args[1] >= 0 else [None] * 5
        trials.append(dict(key=r["key"], votes=votes))
        buffer.extend(votes)
        if len(buffer) >= 200:
            fill(buffer)
            buffer = []
    fill(buffer)
    save(dst, dict(tag=tag, trials=trials))
    return trials


def examples(name, meta):
    for _, seed, rows in groups(meta):
        folder = OLD / "pred" if name in (*HISTORY, "puente") else ROOT / "red"
        with (
            np.load(ROOT / f"color/{seed}.npz", allow_pickle=False) as f,
            np.load(ROOT / f"puntos/{seed}.npz", allow_pickle=False) as a,
            np.load(folder / f"{seed}.npz", allow_pickle=False) as old,
        ):
            z, p, q = dict(f), dict(a), old["q"]
        for j, r in enumerate(rows):
            stamp = clock(len(p["pix"][j]), r["fps"])
            args = inputs({k: v[j] for k, v in p.items()}, {k: v[j] for k, v in z.items()}, q[j], stamp)
            if p["ok"][j]:
                yield r, args
            else:
                yield r, (args[0], -1.0, *args[2:])


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name in (*TEST, "historico", "factores"):
            assert (HERE / "Politica.json").exists()
        v = extract(name)
        print(name, len(v), sum(all(t["votes"]) for t in v), flush=True)
