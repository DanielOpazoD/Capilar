"""Sustituir una referencia manteniendo tejido, mano, desenlace y movimiento."""

import torch
import numpy as np
from bancos144 import ROOT, CACHE, write
from campo144 import truth, profiles
from inferir146 import infer
from referencias144 import optics, merge


def compare():
    rows, x, *_ = profiles("estres")
    assert len(rows) == len(x) == 768
    by = {(r["seed"], r["slot"]): r["idx"] for r in rows}
    alt = np.array([by[r["seed"], r["slot"] ^ 2] for r in rows])
    assert np.all(alt[alt] == np.arange(len(x)))
    assert all(rows[i]["T"] == rows[j]["T"] for i, j in enumerate(alt))
    d, _ = truth("estres", rows)
    choose = np.array([r["T"] is not None for r in rows])
    hand = np.array([r["seed"] for r in rows])
    ref = None
    result = {}
    for label, start, end in [
        ("original", 178, 178),
        ("halo", 178, 185),
        ("falange", 185, 192),
        ("ambas", 178, 192),
    ]:
        a = x.copy()
        a[:, :, start:end] = x[alt, :, start:end]
        z = infer(a, False, False)
        if ref is None:
            ref = z["level"]
        value, u, w = merge(z, optics(a))
        allv = np.concatenate([z["level"], value[:, None]], axis=1)
        delta = np.abs(z["level"] - ref).max((0, 2))
        assert delta[2] == 0
        if label == "halo":
            assert delta[1] == 0
        if label == "falange":
            assert delta[0] == 0
        err = np.abs(allv[:, :, -3:] - d[:, None, -3:]).mean(2)
        if label == "original":
            base = err

        def stats(ok):
            diff = err[ok] - base[ok]
            ids = np.unique(hand[ok])
            grouped = np.array([diff[hand[ok] == i].mean(0) for i in ids])
            weights = np.random.default_rng(149).multinomial(
                len(ids), [1 / len(ids)] * len(ids), size=10000
            ) / len(ids)
            return dict(
                n=int(ok.sum()),
                mae=err[ok].mean(0).tolist(),
                delta=diff.mean(0).tolist(),
                interval=np.quantile(
                    weights @ grouped, [0.025, 0.975], axis=0
                ).tolist(),
            )

        result[label] = dict(
            slow=stats(choose), controls=stats(~choose), maxChange=delta.tolist()
        )
    write(ROOT / "r149/Intercambio.json", result)


if __name__ == "__main__":
    torch.set_num_threads(1)
    compare()
