"""Conservar las observaciones de desarrollo, sin usar 149, 155, 161 ni 167."""

import torch, numpy as np
import bancos144 as b
from bancos150 import stack152
from bancos156 import stack157
from bancos162 import CACHE, ROOT, read, policy154, policy148, PAST, source, write
from referencias144 import historic
from confirmar147 import observe, decide as base
from confirmar153 import uncertain, decide as earlier, contradicted
from confirmar159 import inputs, decide
from reloj159 import motion, signals, variants
from reloj153 import features, times
from reloj141 import subset


def load():
    d, h, z, o = b.stack("old"), b.stack("140"), b.stack("146"), historic()
    n, q = stack152(), stack157()
    f = observe(z, o, h, b.votes(), b.policy142()["gate"])
    first, m = base(f, policy148()["gate"])
    mask = f["persistent"] & (first | d["previous"])
    with np.load(b.CACHE / "norm.npz") as g:
        np.testing.assert_array_equal(g["consider"], mask)
        risk = np.ones(len(mask))
        risk[mask] = g["risk"]
        conflict = np.zeros(len(mask), bool)
        conflict[mask] = contradicted(g)
    old = policy154()
    last = read(ROOT.parent / "Ciclos156/r159/Politica.json")
    a, margin = earlier(n, m, f, risk, d["previous"], old["gate"], conflict)
    design = inputs(n, q, f, m, risk, d["previous"])
    sel, confidence = decide(a, margin, design, last["gate"])
    assert a.sum() == 1723 and sel.sum() == 1731 and not np.any(sel & ~d["ok"])
    flow = np.concatenate([motion(np.load(source(k) / "x.npy")) for k in PAST])
    # El reloj 154 dejó fuera este grupo de manos.
    args = features(d, h, z, o, n)
    c = np.empty(len(sel))
    for j, model in enumerate(old["clock"]["models"]):
        ix = d["fold"] == j
        c[ix] = times([x[ix] for x in args], [model])[old["clock"]["name"]]
    print(
        "base",
        len(sel),
        sel.sum(),
        "persistent",
        f["persistent"].sum(),
        (f["persistent"] & ~d["ok"]).sum(),
    )
    keep = dict(
        past=sel,
        prior=d["prior"],
        original=d["original"],
        anchor=d["anchor"],
        previous=d["previous"],
        margin=m,
        strict=a,
        confidence=confidence,
        persistent=f["persistent"],
        terminal=f["terminal"],
        unc=f["uncertainty"],
        score=f["score"],
        t=d["t"],
        ok=d["ok"],
        hand=d["hand"],
        fold=d["fold"],
        batch=d["batch"],
        clock=c,
        flow=flow,
        signals=design[0],
        support=design[1],
        raw=f["raw"],
        df=q["level"],
        vote=q["vote"],
        sigma=q["sigma"],
    )
    for k, v in keep.items():
        print(k, v.shape, np.isfinite(v).all())
    np.savez(CACHE / "history.npz", **keep)


if __name__ == "__main__":
    torch.set_num_threads(1)
    load()
