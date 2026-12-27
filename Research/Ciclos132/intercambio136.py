"""Intervención exploratoria sobre perfiles ópticos. No modifica la admisión."""
import numpy as np
import torch
from bancos132 import films, CACHE, ROOT, write, folder
from inferir134 import load, infer


def main():
    torch.set_num_threads(2)
    rr, data, _ = films("estres137")
    rows = {(r["seed"], r["slot"]): r for r in rr}
    f = np.load(CACHE / "trayectorias/estres.npz")
    lookup = dict(zip(f["keys"], f["recovery"]))
    ids = []
    for h in sorted({r["seed"] for r in rr}):
        for j in range(0, 8, 2):
            a, b = rows[h, j], rows[h, j+1]
            diff = lookup[a["key"]] - lookup[b["key"]]
            end = .125 + 5.75 + max(r["onset"]-r["start"] for r in (a,b))
            if np.max(abs(diff[f["seconds"] <= end])) < 1e-6:
                ids.extend([a["idx"], b["idx"]])
    assert len(ids) == 464
    x = data.x[ids].copy()
    nets = load()
    baseline = np.load(folder("estres137")/"134.npz")["q"][ids]
    twin = np.arange(len(x)) ^ 1
    rgb = np.arange(192,244).reshape(13,4)[:,:3].reshape(-1)
    results = {}
    for treatment in ["observed", "frozen", "swapRGB", "swapReferences"]:
        z = x.copy()
        if treatment == "frozen":
            z[:,22:] = x[:,21:22]
        if treatment == "swapRGB":
            z[:,22:,rgb] = x[twin][:,22:,rgb]
        if treatment == "swapReferences":
            z[:,22:,178:192] = x[twin,22:,178:192]
        q = infer(nets,z)["q"]
        assert np.max(abs(q[:,:22]-baseline[:,:22])) < 1e-5
        if treatment == "observed":
            assert np.max(abs(q-baseline)) < 1e-5
        curve = {}
        for i in (21,25,29,33):
            d = q[1::2,i,2,1] - q[::2,i,2,1]
            score = np.where(abs(d)<1e-6,.5,(d>0).astype(float))
            hand = score.reshape(-1,4).mean(1)
            boot = np.random.default_rng(136).choice(hand, (10000,len(hand))).mean(1)
            curve[str(.5+.25*i)] = dict(pairs=len(d), hands=len(hand),
                ties=int((score==.5).sum()), win=float(hand.mean()),
                gap=float(d.mean()), ci=np.quantile(boot,[.025,.975]).tolist())
        results[treatment] = curve
        print(treatment, [(v['ties'],round(v['win'],3)) for v in curve.values()], flush=True)
    write(ROOT/"r137/Intercambio.json", results)


if __name__ == "__main__":
    main()
