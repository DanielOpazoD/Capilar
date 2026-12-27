"""Contrastes de sensibilidad en los descriptores. Se congela el voto de 136."""

import numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
from bancos162 import ROOT, previous, folder, read, write, load_np, policy148, policy154
from campo162 import profiles
from lector148 import screen
from inferir152 import infer
from inferir157 import infer as infer157
from confirmar153 import decide, uncertain
from confirmar159 import inputs, decide as select
from estres154 import intervene
from lector166 import last_policy
from evidencia165 import signals, decision
from reloj159 import motion
from inferir164 import infer as infer164


def run(k):
    torch.set_num_threads(1)
    change = np.array(read(previous.ROOT / "r149/Comun.json")["change"])
    path = folder("estres167")
    data = load_np(path / "detector.npz")
    rows, x, *_ = profiles("estres")
    x = x.copy()
    x[:, :, :172] = 0
    rr = [r for r in rows if r["idx"] is not None]
    truth = np.array([r["T"] is not None for r in rr])
    keys = np.array([r["key"] for r in rr])
    y = intervene(x, change, k)
    n = infer(y, False, False)
    q = infer157(y, False, False)
    base, m, f, _ = screen(y, policy148())
    risk, conflict = uncertain(y, f["persistent"])
    prior, margin = decide(
        n, m, f, risk, data["previous"], policy154()["gate"], conflict
    )
    design = inputs(n, q, f, m, risk, data["previous"])
    a, _ = select(prior, margin, design, last_policy()["gate"])
    past = a
    obs = signals(past, data["previous"], f, m, design, q, motion(y))
    before, _ = decision(obs, infer164(y), read(ROOT / "r165/Politica.json")["gate"])
    original = {
        r["key"]: r["diagnostic"]["anatomy"]["accepted"]
        for r in read(ROOT / "r167/LecturasEstres.json")
        if r["idx"] is not None
    }
    a = before & np.array([original[key] for key in keys])
    if k == "original":
        np.testing.assert_array_equal(before, data["brain"])
        np.testing.assert_array_equal(past, data["past"])
        np.testing.assert_array_equal(a, data["sel"])
        np.testing.assert_array_equal(prior, data["frozen"])
        np.testing.assert_array_equal(base, data["base"])
    initial = load_np(path / "157.npz")
    delta = np.max(abs(q["vote"] - initial["vote"]), axis=(0, 2))
    if k in ("plus", "minus"):
        assert delta[2] < 0.0001

    def report(v, b):
        return dict(
            valid=int((v & truth).sum()),
            fp=keys[v & ~truth].tolist(),
            added=int((v & ~b & truth).sum()),
            lost=int((b & ~v & truth).sum()),
        )

    out = dict(
        previous=report(past, data["past"]),
        current=report(a, data["sel"]),
        newFalse=keys[a & ~past & ~truth].tolist(),
        maxLogit=delta.tolist(),
    )
    print(k, out["current"], flush=True)
    return k, out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        results = dict(
            pool.map(run, ["original", "plus", "minus", "ring", "shaft", "nonlinear"])
        )
    write(ROOT / "r167/Intervenciones.json", results)
