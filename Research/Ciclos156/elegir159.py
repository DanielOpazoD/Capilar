"""Elegir en desarrollo hasta 143. No abrir 161 ni leer sus predicciones."""

import sys
import numpy as np, torch
import bancos150 as prior
import bancos144 as b
from bancos156 import ROOT, PAST, source, policy154, policy148, write, stack157
from referencias144 import historic
from confirmar147 import observe, decide as base
from confirmar153 import uncertain, decide as earlier, contradicted
from confirmar159 import inputs, decide, train
from reloj159 import motion, train as clock
from desarrollo139 import summary


def main(dry):
    torch.set_num_threads(1)
    d, h, z, o = b.stack("old"), b.stack("140"), b.stack("146"), historic()
    n = prior.stack152()
    q = n if dry else stack157()
    f = observe(z, o, h, b.votes(), b.policy142()["gate"])
    first, m = base(f, policy148()["gate"])
    mask = f["persistent"] & (first | d["previous"])
    cache = b.CACHE / "norm.npz"
    if cache.exists():
        with np.load(cache) as g:
            np.testing.assert_array_equal(g["consider"], mask)
            risk = np.ones(len(mask))
            risk[mask] = g["risk"]
            conflict = np.zeros(len(mask), bool)
            conflict[mask] = contradicted(g)
    else:
        risk, conflict = uncertain(
            np.concatenate([np.load(source(k) / "x.npy") for k in PAST]), mask
        )
    frozen = policy154()
    a, margin = earlier(n, m, f, risk, d["previous"], frozen["gate"], conflict)
    assert a.sum() == 1723 and not np.any(a & ~d["ok"])
    design = inputs(n, q, f, m, risk, d["previous"])
    gate, tests = train(design, f, a, d)
    sel, _ = decide(a, margin, design, gate)
    assert np.all(sel[a]) and not np.any(sel & ~d["ok"])
    flow = np.concatenate([motion(np.load(source(k) / "x.npy")) for k in PAST])
    timer, clocks = clock(d, h, z, o, n, q, flow, sel, frozen["clock"])
    report = dict(
        frozen=summary(d, a),
        added=summary(d, sel & ~a),
        selected=summary(d, sel),
        gate=gate["name"],
        clock=timer["name"],
        tests=tests,
        clocks=clocks,
    )
    for k, v in tests.items():
        print(k, v["pooled"]["all"], v["held"]["all"], flush=True)
    print(
        "choice", gate["name"], timer["name"], clocks[timer["name"]]["all"], flush=True
    )
    if not dry:
        write(ROOT / "r159/Desarrollo.json", report)
        write(
            ROOT / "r159/Politica.json",
            dict(
                gate=gate,
                clock=timer,
                profiles=len(a),
                hands=len(np.unique(d["hand"])),
                banks=PAST,
            ),
        )


if __name__ == "__main__":
    main("--ensayo" in sys.argv)
