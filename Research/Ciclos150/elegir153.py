"""Calibración sobre desarrollo. Se excluyen 149 y todos los vídeos de 155."""

import sys, numpy as np, torch
from bancos150 import ROOT, PAST, previous as b, policy148, stack152, write, source
from referencias144 import historic
from confirmar147 import observe, decide as past
from confirmar153 import learn, decide, uncertain, contradicted
from reloj153 import train
from desarrollo139 import summary


def main(dry):
    torch.set_num_threads(1)
    old, h, z, o = b.stack("old"), b.stack("140"), b.stack("146"), historic()
    n = z if dry else stack152()
    f = observe(z, o, h, b.votes(), b.policy142()["gate"])
    a, m = past(f, policy148()["gate"])
    mask = f["persistent"] & (a | old["previous"])
    cache = b.CACHE / "norm.npz"
    if cache.exists():
        with np.load(cache) as g:
            np.testing.assert_array_equal(g["consider"], mask)
            risk = np.ones(len(a))
            risk[mask] = g["risk"]
            conflict = np.zeros(len(a), bool)
            conflict[mask] = contradicted(g)
    else:
        risk, conflict = uncertain(
            np.concatenate([np.load(source(k) / "x.npy") for k in PAST]), mask
        )
    gate, tests = learn(n, m, f, risk, old)
    sel, _ = decide(n, m, f, risk, old["previous"], gate, conflict)
    assert not np.any(sel & ~old["ok"])
    clock, clocks = train(old, h, z, o, n, sel)
    report = dict(
        earlier=summary(old, a),
        corrected148=summary(
            old, a | (mask & (risk + 0.012 * np.maximum(-m, 0) < 0.031))
        ),
        veto=summary(old, a & ~sel),
        added=summary(old, sel & ~a),
        selected=summary(old, sel),
        gate=gate["name"],
        clock=clock["name"],
        tests=tests,
        clocks=clocks,
    )
    for k, v in tests.items():
        print(k, v["pooled"]["all"], v["oof"]["all"], flush=True)
    print(gate["name"], clock["name"], clocks[clock["name"]], flush=True)
    if not dry:
        write(ROOT / "r153/Desarrollo.json", report)
        write(
            ROOT / "r153/Politica.json",
            dict(
                gate=gate,
                clock=clock,
                profiles=len(a),
                hands=len(np.unique(old["hand"])),
                banks=PAST,
            ),
        )


if __name__ == "__main__":
    main("--ensayo" in sys.argv)
