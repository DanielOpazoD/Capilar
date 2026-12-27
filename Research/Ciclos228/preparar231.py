from rutas228 import ROOT, T, LAST, DEV, read, write
from senal231 import features, fit, estimate
from optica225 import predict
import numpy as np
import sys
import bosque231 as et


def fit_group(d, n, w):
    t, g, b, c, when, t2, old, x, s, z, clocks = [
        d[k] for k in ("t", "g", "b", "c", "when", "t2", "net", "x", "s", "z", "clocks")
    ]
    h, date, checks = predict(x, old, b, when, s, clocks, z, t2)
    a = features(x, n, old, s, z, t2, checks, clocks, w)
    model = fit(a, t, np.ones(len(t), bool), c)
    tree_x = et.data(a)
    forest = et.train(tree_x, t, t2, np.ones(len(t), bool), c)
    packed = et.export(forest)
    vals = et.apply(tree_x, packed)
    np.testing.assert_allclose(vals, forest.predict(tree_x), atol=1e-9)
    full = np.column_stack([estimate(a, model), vals])
    cv = np.zeros_like(full)
    for k in DEV:
        mask = g == k
        tree = et.train(tree_x, t, t2, ~mask, c)
        cv[mask] = np.column_stack(
            [estimate(a, fit(a, t, ~mask, c))[mask], tree.predict(tree_x[mask])]
        )
        print("campaña", k, flush=True)
    for k in ["physical", "basis", "basic"]:
        del a[k]
    return dict(**a, t=t, g=g, c=c, full=full, cv=cv, h=h, date=date), model, packed


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    d = dict(np.load(LAST / "dev.npz"))
    test = "--ensayo" in sys.argv
    if test:
        n = d["net"]
    else:
        from inferir229 import infer

        out = []
        for k, block in enumerate(np.array_split(d["x"], 8)):
            out.append(infer(block))
            print("red", k + 1, flush=True)
        n = np.concatenate(out)
        np.savez(T / "pronostico.npz", n=n)
    w = read(ROOT / "Ruido.json")["w"]
    a, m, packed = fit_group(d, n, w)
    print("ajuste", len(a["t"]), flush=True)
    np.savez(T / ("ensayo.npz" if test else "ajuste.npz"), **a)
    if not test:
        write(ROOT / "Modelo231.json", dict(w=w, model=m))
        np.savez_compressed(ROOT / "Bosque231.npz", **packed)
