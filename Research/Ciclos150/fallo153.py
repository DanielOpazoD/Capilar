"""Regresión sobre la intervención fallida publicada en 149. Es desarrollo."""

import numpy as np, torch
from bancos150 import ROOT, read, write, previous, policy148
from campo144 import profiles
from inferir152 import infer
from lector148 import screen
from estres154 import intervene
from confirmar153 import uncertain, decide


def test():
    torch.set_num_threads(1)
    data = read(previous.ROOT / "r149/Comun.json")
    prior = read(previous.ROOT / "r149/LecturasEstres.json")
    rr, x, *_ = profiles("estres")
    keys = data["trials"]["minus"]["controls"]
    rows = [r for r in rr if r["key"] in keys]
    v = intervene(x[[r["idx"] for r in rows]], np.array(data["change"]), "minus")
    v[:, :, :172] = 0
    assert len(rows) == 1 and rows[0]["T"] is None
    previous136 = np.array([bool(r["last"]) for r in prior if r["key"] in keys])
    base, m, f, _ = screen(v, policy148())
    risk, conflict = uncertain(v, f["persistent"])
    s, _ = decide(
        infer(v, False, False),
        m,
        f,
        risk,
        previous136,
        read(ROOT / "r153/Politica.json")["gate"],
        conflict,
    )
    assert base.all() and conflict.all() and not s.any()
    write(
        ROOT / "r153/Regresion.json",
        dict(
            keys=keys,
            baseline=base.tolist(),
            fixed136=previous136.tolist(),
            veto=conflict.tolist(),
            current=s.tolist(),
        ),
    )


if __name__ == "__main__":
    test()
