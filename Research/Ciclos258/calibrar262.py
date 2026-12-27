"""Desarrollo y sensibilidad de las decisiones, con predicciones fuera de campaña."""

import numpy as np
from rutas258 import ROOT, DEV, T, write
from regla262 import decide
from riesgo261 import load, proposal
from regla250 import measures


def counts(keep, when, target, mask):
    ok = keep & mask & np.isfinite(target)
    e = abs(when - target)[ok]
    return dict(
        n=int(ok.sum()),
        fp=int((keep & mask & ~np.isfinite(target)).sum()),
        hit=int(sum(e < 0.5)),
        mae=float(e.mean()) if len(e) else None,
        large=int(sum(e >= 1)),
    )


def train(piloto):
    a, d = load(piloto)
    q = np.load(T / ("riesgoP.npy" if piloto else "riesgo.npy"))
    target = a["target"]
    slow = (target >= 6) & (target < 8)
    old = a["admitted"]
    t = a["t"]
    g = a["g"]
    z = d["z"]
    pairs = np.load(T / "dev.npz")["pairs"]
    full = np.ones(len(t), bool)
    seeds = np.load(T / "dev.npz")["seed"]
    assert not np.any(q[:, 3] < 0)

    def summary(rule, mask=full, soft=0):
        ok, when, gain, veto, _ = decide(a, d, q, rule, soft)
        return dict(
            total=counts(ok, when, target, mask),
            slow=counts(ok, when, target, mask & slow),
            gained=counts(gain, when, target, mask),
            nHands=len(np.unique(seeds[mask & gain])),
            gainedSlow=counts(gain, when, target, mask & slow),
            lost=counts(old & veto, t, target, mask),
            veto=counts(veto & (a["prior"] > 1), t, target, mask),
        )

    base = dict(margin=1.5, weight=0.50)
    dev = dict(
        base=counts(old, t, target, full),
        baseSlow=counts(old, t, target, slow),
        rule=base,
        candidate=summary(base),
        ablation={},
        folds={},
        stress={},
        clock={},
    )
    for k in DEV:
        out = g != k
        dev["folds"][str(k)] = dict(
            held=summary(base, ~out),
            other=summary(base, out),
            prior=counts(old, t, target, slow & out),
            heldPrior=counts(old, t, target, slow & ~out),
        )
    for h in (1.0, 1.25, 1.5, 1.75, 2.0):
        dev["stress"][str(h)] = summary(dict(base, margin=h))
    dev["stress"]["relaxed"] = summary(base, soft=0.25)
    ok, date, gain, veto, tests = decide(a, d, q, base)
    for key in tests:
        pool = (
            ~old
            & ~veto
            & np.logical_and.reduce([v for k, v in tests.items() if key != k])
        )
        dev["ablation"][key] = counts(pool, proposal(a, d["cv"], z), target, full)
    i, j = pairs[:, [0, 2]].ravel(), pairs[:, [4, 6]].ravel()
    cv = d["cv"]
    for key, value in [
        ("244", t),
        ("258", z[:, 1]),
        ("unpaired", t + cv[:, 0]),
        ("paired", t + cv[:, 1]),
        ("center", t + cv[:, 3]),
        ("outer", t + cv[:, 4]),
        ("oblique", t + cv[:, 5]),
        ("candidate", date),
    ]:
        delta = value[j] - value[i]
        dev["clock"][key] = dict(
            amongSlow=counts(full, value, target, slow),
            kept=counts(old, value, target, slow),
            motion=float(abs(delta).mean()),
            bias=float(delta.mean()),
            pairs=len(delta),
        )
    s = measures(a)
    easy = (
        ~old
        & ~a["veto"]
        & (a["late"] > 0.8)
        & (a["t"] < 8)
        & (s[:, 0] > 2.5)
        & (s[:, 1] > 2)
        & a["available"]
        & (a["oldlow"] > 0.85)
        & (z[:, 3] > 0.8)
    )
    dev["permissive"] = counts(easy, proposal(a, cv, z), target, full)
    assert not np.any(gain & old)
    print("244", dev["baseSlow"], "262", dev["candidate"])
    print("Sensibilidad", [(k, s["gained"]) for k, s in dev["stress"].items()])
    print(dev["permissive"])
    print(
        [
            (k, round(v["bias"], 4), round(v["motion"], 4), v["amongSlow"]["hit"])
            for k, v in dev["clock"].items()
        ]
    )
    if not piloto:
        write(ROOT / "Regla262.json", base)
        write(ROOT / "Desarrollo262.json", dev)


if __name__ == "__main__":
    import sys

    train("--piloto" in sys.argv)
