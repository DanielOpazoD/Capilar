"""Comprobar qué parte de la precisión sobrevive al intercambiar las referencias entre manos."""

import json

import numpy as np
from scipy.stats import rankdata

from paneles558 import HERE


def check(f, name):
    d = dict(np.load(HERE / f, allow_pickle=False))
    take = (d["cut"] == 8) & d["visible"] & (d["y"] >= 6)
    x = d[name][take].reshape(-1, 3)
    y = d["y"][take].reshape(-1, 3)
    assert np.all(y == y[:, 0:1]) and np.all(
        d["seed"][take].reshape(-1, 3) == d["seed"][take][::3, None]
    )
    group = d["group"][take][::3]
    r = np.random.default_rng(562003)
    n = len(y)
    a = np.repeat(np.arange(n)[None, :], 10000, 0)
    for k in np.unique(group):
        ix = np.flatnonzero(group == k)
        a[:, ix] = ix[np.argsort(r.random((len(a), len(ix))), axis=1)]
    b = r.integers(n, size=a.shape)
    actual = abs(x - y).mean(1)
    prior = abs(7 - y).mean(1)
    shuffled = abs(x[None, :, :] - y[a]).mean((1, 2))
    avg = x.mean(1)
    t = y[:, 0]
    rho = np.corrcoef(avg, t)[0, 1]
    slope = np.polyfit(t, avg, 1)[0]

    def ranks(x, y):
        a = rankdata(x, axis=-1)
        b = rankdata(y, axis=-1)
        a -= a.mean(-1, keepdims=True)
        b -= b.mean(-1, keepdims=True)
        return (a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1))

    return dict(
        spearman=float(ranks(avg, t)),
        ICspearman=np.quantile(ranks(avg[b], t[b]), [0.025, 0.975]).tolist(),
        p05Permutado=float(np.quantile(shuffled, 0.05)),
        manos=n,
        mae=float(actual.mean()),
        siete=float(prior.mean()),
        maePermutado=float(shuffled.mean()),
        ventajaVsPermutado=float(shuffled.mean() - actual.mean()),
        menorOIgual=float(np.mean(shuffled <= actual.mean())),
        ICdeltaVsSiete=np.quantile(
            (actual - prior)[b].mean(1), [0.025, 0.975]
        ).tolist(),
        pendiente=float(slope),
        correlacion=float(rho),
    )


def main():
    out = {
        k: check(f, n)
        for k, f, n in [
            ("562", "Examen562.npz", "estimate"),
            ("562replica", "ExamenR562.npz", "estimate"),
            ("562R", "ExamenR562.npz", "memory"),
        ]
    }
    (HERE / "Informacion562.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for k, v in out.items():
        print(
            k, " ".join([f"{a} {b:.3f}" for a, b in v.items() if isinstance(b, float)])
        )


if __name__ == "__main__":
    main()
