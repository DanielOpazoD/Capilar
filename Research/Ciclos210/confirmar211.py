"""Control del riesgo de anunciar un cruce antes de tiempo o en una detención."""

import numpy as np
from rutas210 import ROOT, T, A, DEV, write
from secuencia211 import predict
from datos186 import transform

CLOSE = 0.625 + 0.25 * np.arange(38)


def trace(seq):
    prob, center, width, hit = seq.transpose(2, 0, 1)
    # Cada toma solo puede dar un primer anuncio. La evidencia debe sostenerse.
    evidence = prob + 2 * hit - 1.2 * width
    prev = np.concatenate([evidence[:, :1] - 100, evidence[:, :-1]], 1)
    jitter = np.abs(np.diff(center, 1, axis=1, prepend=center[:, :1]))
    conservative = np.minimum(evidence, prev) - 2 * jitter
    return np.where(center + 0.50 <= CLOSE[: seq.shape[1]], conservative, -100)


def combined(seq, hazard):
    # Usar sólo la masa acumulada hasta cada cierre.
    accumulated = hazard[:, : seq.shape[1]].astype(float).cumsum(1)
    return trace(seq) - 0.8 * np.log((1 - accumulated).clip(1e-8))


def decide(seq, hazard, cut, adaptive=True):
    score = combined(seq, hazard)
    yes = score > cut
    if not adaptive:
        yes[:, :-1] = False
    chosen = np.where(yes.any(1), yes.argmax(1), -1)
    return chosen, seq[np.arange(len(seq)), chosen, 1]


def fit():
    import torch

    torch.set_num_threads(1)
    from hazard200 import infer_hazard

    data = []
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as z:
            x = transform(z["x"])
            seq = predict(x)
            np.savez(T / f"seq{k}.npz", keys=z["keys"], z=seq)
            data.append((seq, z["y"][:, 1], infer_hazard(x)))
    seq, t, hz = [np.concatenate(v) for v in zip(*data)]
    score = combined(seq, hz)
    unsafe = (t[:, None] <= 0) | (t[:, None] > CLOSE - 0.25)
    assert np.isfinite(t).all()
    out = dict(n=len(t), negative=int((t <= 0).sum()))
    for name, flex in [("variable", True), ("fixed", False)]:
        bound = (
            float((score[unsafe] if flex else score[unsafe[:, -1], -1]).max()) + 0.65
        )
        idx, date = decide(seq, hz, bound, flex)
        ok = idx >= 0
        assert not unsafe[ok, idx[ok]].any()
        out[name] = dict(
            bound=bound,
            count=int(ok.sum()),
            hit=int((abs(t[ok] - date[ok]) < 0.5).sum()),
            meanClose=float(CLOSE[idx[ok]].mean()) if ok.any() else None,
        )
    print(out)
    write(ROOT / "Confirmacion.json", out)


if __name__ == "__main__":
    fit()
