"""Intervenciones causales en perfiles históricos. No leer el examen 149."""

import sys
import numpy as np
import torch
from r146.red146 import Net
from inferir146 import infer
from referencias144 import optics, merge
from bancos144 import ROOT, source, read, write, previous
from pesos146 import load


def run(trained):
    torch.set_num_threads(1)
    torch.manual_seed(9)
    nets = load() if trained else [Net(i).eval() for i in range(12)]
    a = np.load(source("143") / "x.npy", mmap_mode="r")
    # Una toma por intervalo de la lista, más el falso compartido de la ronda anterior.
    rows = read(previous.ROOT / "r143/Lecturas.json")
    old = next(r["idx"] for r in rows if r["T"] is None and r["event"])
    ix = np.r_[old, np.arange(0, len(a), 15)]
    x = np.array(a[ix])

    def get(u):
        return infer(u, True, False, nets)

    ref = get(x)
    rng = np.random.default_rng(96)
    results = {}
    for name, lo, hi, blind in [
        ("halo", 178, 185, [1, 2]),
        ("falange", 185, 192, [0, 2]),
        ("ambas", 178, 192, [2]),
        ("prior", 0, 172, [0, 1, 2, 3]),
        ("reposoExterno", 175, 178, [0, 1, 2, 3]),
    ]:
        v = x.copy()
        v[:, :, lo:hi] = rng.normal(size=v[:, :, lo:hi].shape)
        alt = get(v)
        diff = np.max(
            [
                abs(ref[k] - alt[k]).max(
                    axis=tuple(i for i in range(ref[k].ndim) if i != 1)
                )
                for k in ref
            ],
            0,
        )
        assert np.max(diff[blind]) < 1e-6, (name, diff)
        if lo == 178 or lo == 185:
            assert diff[3] > 0.001
            if name != "ambas":
                assert diff[int(lo == 185)] > 0.001
        results[name] = diff.tolist()
    v = x.copy()
    v[:, 22:] = rng.normal(size=v[:, 22:].shape)
    alt = get(v)
    change = float(max(abs(ref[k][:, :, :22] - alt[k][:, :, :22]).max() for k in ref))
    assert change < 2e-5
    value, risk, w = merge(ref, optics(x))
    np.testing.assert_allclose(w.sum(1), 1)
    assert np.all(risk > 0)
    # La comprobación de una toma no usa a su gemela ni a su grupo.
    one = get(x[:1])
    delta = float(max(np.max(abs(one[k] - ref[k][:1])) for k in one))
    assert delta < 5e-5
    out = dict(
        n=len(x),
        interventions=results,
        prefix=change,
        alone=delta,
        historicalStop=dict(
            terminalDeficit=ref["level"][0, :, -3:].max(1).tolist(),
            merged=float(value[0, -3:].max()),
            vote=ref["stable"][0, :, -1].tolist(),
        ),
    )
    print(out, flush=True)
    if trained:
        write(ROOT / "r145/Intervenciones.json", out)


if __name__ == "__main__":
    run("--ensayo" not in sys.argv)
