"""Probar estabilidad temporal y persistencia de evidencia con fechas revisables."""

import numpy as np
import torch
from rutas216 import ROOT, DEV, D, read, write
from confirmar211 import CLOSE, combined
from secuencia211 import predict
from hazard200 import infer_hazard
from datos186 import transform
from atlas181 import detail


def lag(v, j):
    return v[:, np.maximum(0, np.arange(v.shape[1]) - j)]


def evidence(seq, hz):
    z, t, width, hit = seq.transpose(2, 0, 1)
    # La supervivencia acumulada sólo suma evidencia hasta el cierre actual.
    mass = hz[:, : t.shape[1]].astype(float).cumsum(1)
    surv = -np.log((1 - mass).clip(1.0e-6))
    dt = np.abs(t - lag(t, 1))
    out = []
    for memory, weight in [(1, 0.25), (2, 0.55), (3, 0.85), (4, 0.25)]:
        # No sumar logits de cierres solapados. Exigir la peor evidencia local.
        x = z + weight * surv - 1.5 * width + 2 * hit - 2 * dt
        lo = np.minimum.reduce([lag(x, i) for i in range(memory + 1)])
        spread = np.maximum.reduce([abs(t - lag(t, i)) for i in range(1, memory + 1)])
        stable = (t + 0.50 <= CLOSE[: t.shape[1]]) & (spread < 0.35) & (width < 0.70)
        out.append(np.where(stable, lo - spread, -100.0))
    return np.stack(out, 2)


def choose(e, seq, bound):
    mask = e > bound
    j = mask.argmax(1)
    return np.where(mask.any(1), j, -1), seq[np.arange(len(j)), j, 1]


def calibrate():
    from ajustar214 import matrix
    from ajustar202 import matrix as old
    from ajustar196 import load

    seq = matrix("seq")
    hz = old("hz")
    _, t, g, *_ = load()
    e = evidence(seq, hz)
    bad = ~np.isfinite(t[:, None]) | (t[:, None] > CLOSE - 0.25)
    trials = []
    for k in range(e.shape[2]):
        # Se calibra el máximo por película de todas sus oportunidades inseguras.
        score = e[:, :, k]
        neg = np.where(bad, score, -100).max(1)
        bound = neg.max() + 0.65
        z = choose(score, seq, bound)
        j = np.full(len(t), -1, int)
        d = np.zeros(len(t))
        for campaign in DEV:
            i = g == campaign
            j[i], d[i] = choose(score[i], seq[i], neg[~i].max() + 0.65)

        def metrics(j, d):
            valid = (j >= 0) & ~bad[np.arange(len(t)), j]
            return dict(
                valid=int(valid.sum()),
                unsafe=int(((j >= 0) & ~valid).sum()),
                hit=int((valid & (abs(t - d) < 0.5)).sum()),
                large=int((valid & (abs(t - d) >= 1)).sum()),
                fast=int((valid & (t < 3)).sum()),
                slow=int((valid & (t >= 6) & (t < 8)).sum()),
            )

        trials.append(
            dict(arm=k, bound=float(bound), cv=metrics(j, d), fit=metrics(*z))
        )
    best = max(
        trials,
        key=lambda x: (
            -x["cv"]["unsafe"],
            min(
                4 * v["hit"] - 3 * v["valid"] - 6 * v["large"]
                for v in [x["cv"], x["fit"]]
            ),
        ),
    )
    assert not best["fit"]["unsafe"]
    return dict(chosen=best, trials=trials)


def run(raw, starts, lengths):
    x = transform(detail(raw))
    seq = predict(x)
    hz = infer_hazard(x)
    old = combined(seq, hz)
    params = read(ROOT / "Cierres219.json")["chosen"]
    new = evidence(seq, hz)[:, :, params["arm"]]
    out = []
    oldcut = read(D / "Confirmacion.json")["variable"]["bound"]
    for i, n in enumerate(lengths):
        result = dict(
            n=int(n),
            start219=float(starts[i]),
            trace=new[i, :n].tolist(),
            prior=old[i, :n].tolist(),
        )
        for k, s, c in [("211", old, oldcut), ("219", new, params["bound"])]:
            idx = np.flatnonzero(s[i, :n] > c)
            result[k] = None
            if len(idx):
                j = idx[0]
                result[k] = dict(
                    t90=float(seq[i, j, 1]),
                    at=float(starts[i] + CLOSE[j]),
                    onset=float(starts[i]),
                )
        out.append(result)
    return out


def pad(raw):
    return np.pad(raw, ((0, 39 - len(raw)), (0, 0), (0, 0)), mode="edge")


def point(d):
    if not d["n"]:
        return dict(n=0, **{"211": None, "219": None}, reason=d["reason"])
    return run(pad(d["raw"])[None], [d["start"]], [d["n"]])[0]


if __name__ == "__main__":
    torch.set_num_threads(1)
    report = calibrate()
    print(report)
    write(ROOT / "Cierres219.json", report)
