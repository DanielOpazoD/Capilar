"""Contrastes de sensibilidad en los descriptores. Se congela el voto de 136."""

import numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
from bancos168 import ROOT, previous, folder, read, write, load_np, policy148, policy154
from campo168 import profiles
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
from inferir170 import infer as infer170
from inferir146 import infer as light
from inferir140 import infer as earlier
from lector172 import initial as intake, finalize


def run(k):
    torch.set_num_threads(1)
    change = np.array(read(previous.ROOT / "r149/Comun.json")["change"])
    path = folder("estres173")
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
    base, m, f, o = screen(y, policy148())
    risk, conflict = uncertain(y, f["persistent"])
    prior, margin = decide(
        n, m, f, risk, data["previous"], policy154()["gate"], conflict
    )
    design = inputs(n, q, f, m, risk, data["previous"])
    a, _ = select(prior, margin, design, last_policy()["gate"])
    past = a
    obs = signals(past, data["previous"], f, m, design, q, motion(y))
    r164 = infer164(y)
    before, _ = decision(
        obs, r164, read(ROOT.parent / "Ciclos162/r165/Politica.json")["gate"]
    )
    original = {
        r["key"]: r["diagnostic"]["anatomy"]["accepted"]
        for r in read(ROOT / "r173/LecturasEstres.json")
        if r["idx"] is not None
    }
    a = before & np.array([original[key] for key in keys])
    if k == "original":
        np.testing.assert_array_equal(before, data["brain"])
        np.testing.assert_array_equal(past, data["past"])
        np.testing.assert_array_equal(a, data["sel"])
        np.testing.assert_array_equal(prior, data["frozen"])
        np.testing.assert_array_equal(base, data["base"])
    old = load_np(path / "old.npz")
    geom = [dict(accepted=original[key]) for key in keys]
    policy = read(ROOT / "r171/Politica.json")
    r = infer170(y)
    first, u, d = intake(old, f, m, y, q, design, prior, r164, r, policy, False)
    events, _ = finalize(
        np.load(path / "start.npy"),
        old,
        earlier(y, True, False),
        light(y, True, False),
        o,
        infer(y, True, False),
        first,
        u,
        d,
        geom,
        r,
        policy,
        False,
    )
    prev = a
    a = np.array([bool(e) for e in events])
    accepted = np.array(
        [
            bool(z["event"])
            for z in read(ROOT / "r173/LecturasEstres.json")
            if z["idx"] is not None
        ]
    )
    if k == "original":
        np.testing.assert_array_equal(a, accepted)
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
        previous=report(prev, data["sel"]),
        current=report(a, accepted),
        newFalse=keys[a & ~prev & ~truth].tolist(),
        maxLogit=delta.tolist(),
    )
    print(k, out["current"], flush=True)
    return k, out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        results = dict(
            pool.map(run, ["original", "plus", "minus", "ring", "shaft", "nonlinear"])
        )
    write(ROOT / "r173/Intervenciones.json", results)
