"""Calibraciones y selección, solo en desarrollo, con manos agrupadas."""

import numpy as np, sys
from bancos168 import ROOT, CACHE, stack170, read, write, sha, folder, load_np
from bancos162 import stack164
from reconstruir168 import temporal, train_domain
from motores133 import apply
from confiar169 import screen, fit_gate
from reloj171 import train, evaluate
from desarrollo139 import summary


def paired():
    z = dict(np.load(CACHE / "domains.npz"))
    y = z["t"] > 0
    calibrations = {}
    report = {}
    for mode in ("mov", "rgb"):
        r = load_np(folder(mode) / "170.npz")
        direct = mode == "rgb"
        table = temporal(r, direct)["descriptors"]
        splits = {}
        for series in np.unique(z["run"]):
            val = z["run"] == series
            assert not set(z["hands"][val]) & set(z["hands"][~val])
            score = apply(table[val], train_domain(r, y, direct, ~val))
            pos = score[y[val]]
            neg = score[~y[val]]
            auc = float(
                ((pos[:, None] > neg).mean() + 0.5 * (pos[:, None] == neg).mean())
            )
            splits[str(series)] = dict(
                hands=len(set(z["hands"][val])), n=len(score), auc=auc
            )
        report[mode] = splits
        calibrations[mode] = train_domain(r, y, direct, np.ones(len(y), bool))
    return calibrations, report


def trial(r):
    # Datos sustitutos para comprobar la interfaz antes de recibir pesos.

    vote = r["vote"]
    level = r["level"]
    mock = dict(
        now=level,
        instant=vote,
        sustain=r["stable"],
        level=level,
        tail=level - level[:, :, -1:],
        sd=r["sigma"],
        state=vote,
        pmf=np.full((*vote.shape[:2], 39), 1 / 39),
    )
    return mock


def main(dry):
    history = ROOT.parents[1] / "build/ciclos162/history.npz"
    assert sha(history) == read(ROOT / "r168/Historico.json")["history"]
    d = dict(np.load(history))
    d["previousDate"] = np.load(CACHE / "previous.npy")
    assert np.isfinite(d["clock"]).all() and np.isfinite(d["previousDate"]).all()
    r164 = stack164()
    if dry:
        from motores133 import calibrate

        r = trial(r164)
        mock = calibrate(temporal(r)["descriptors"], d["ok"], d["persistent"])
        domain = dict(rgb=mock, mov=mock)
        split = {}
    else:
        r = stack170()
        domain, split = paired()
    gate, chosen, variants = fit_gate(d, r164, r, domain)
    policy = dict(domain=domain, gate=gate)
    admit, u = screen(d, r164, r, policy, False)
    assert not (admit & ~d["ok"]).any()
    timing, clocks = train(d, u, r, admit)
    policy["clock"] = timing
    y, v, z = evaluate(d["clock"], d["previousDate"], d, u, r, timing, False)
    out = dict(
        n=len(admit),
        hands=len(set(d["hand"])),
        domain=split,
        gate=chosen,
        clock=timing["name"],
        choices=variants,
        comparisons=clocks,
        base154=summary(d, d["strict"], d["clock"]),
        base136=summary(d, d["previous"], d["previousDate"]),
        before=summary(d, admit),
        after=summary(d, admit & ~v, y),
    )
    for k in ["base154", "base136", "before", "after"]:
        print(k, out[k]["all"], flush=True)
    print("selected", chosen, timing["name"], flush=True)
    if not dry:
        write(ROOT / "r171/Desarrollo.json", out)
        write(ROOT / "r171/Politica.json", policy)


if __name__ == "__main__":
    main("--ensayo" in sys.argv)
