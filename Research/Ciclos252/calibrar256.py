"""Selección exclusiva en desarrollo. Una política para archivo, examen y confirmación."""

import itertools, sys
import numpy as np
from rutas252 import LAST, T, ROOT, DEV, write
from calibrar250 import metrics
from regla256 import candidate, decide, margins, clocks


def calibrate(a, c, z, clock, center):
    t = a["target"]
    ref = a["t"]
    g = a["g"]
    admitted = a["admitted"]
    slow = (t >= 6) & (t < 8)
    fast = t < 3

    def report(ok, est):
        return {
            k: metrics(t, ok & pick, est)
            for k, pick in [
                ("all", np.ones(len(t), bool)),
                ("slow", slow),
                ("fast", fast),
            ]
        }

    before = report(admitted, ref)
    q = margins(a, c, z, clock, center)
    common, extra = clocks(a, z, clock, center)
    choice = dict(thresholds=[50, 1, 50, 50, 50, 0], common=0, weight=0.0, extra=0)
    changes = []
    best = 0
    for j, w in [(1, 1.0)] + list(itertools.product([2, 3, 4], [0.20, 0.40, 0.65])):
        est = ref + common[:, j] * w * (a["late"] > 0.8)
        after = report(admitted, est)
        gain = []
        for k in DEV:
            use = admitted & slow & (g == k)
            gain.append(float(np.mean(abs(t[use] - ref[use]) - abs(t[use] - est[use]))))
        changes.append(dict(j=j, w=w, after=after, gain=gain))
        if any(
            after[k]["large"] > before[k]["large"]
            or after[k]["hit"] < before[k]["hit"]
            or after[k]["mae"] > before[k]["mae"]
            for k in before
        ):
            continue
        if sum(v > 0 for v in gain) < 3:
            continue
        score = (
            np.mean(gain)
            - 0.5 * np.std(gain)
            + 0.0005 * (after["slow"]["hit"] - before["slow"]["hit"])
        )
        if score > best:
            choice.update(common=j, weight=w)
            best = score
    est = ref + common[:, choice["common"]] * choice["weight"] * (a["late"] > 0.8)
    subset = (q[:, 0] > 2) & ~admitted
    args = [
        {k: v[subset] for k, v in a.items()},
        c[subset],
        z[subset],
        clock[subset],
        center[subset],
        q[subset],
    ]
    grid = itertools.product(
        [2.7, 3.6, 4.5],
        [0.55, 0.75, 0.9],
        [-2.0, 0.0, 0.75, 1.25],
        [-0.1, 0.65, 1.0, 1.35],
        [0.35, 1.0, 2.0],
        [0.15, 0.35, 0.60],
    )
    best = 0
    checked = set()
    tried = feasible = 0
    for param in grid:
        tried += 1
        local = candidate(*args, param)
        if local.sum() < 3 or local.tobytes() in checked:
            continue
        if (candidate(*args, param, relax=0.35) & ~np.isfinite(t[subset])).any():
            continue
        ok = np.zeros(len(t), bool)
        ok[subset] = local
        # No seleccionar una única campaña o una única mano.
        if len(np.unique(g[ok & slow])) < 3:
            continue
        checked.add(local.tobytes())
        for j, dt in enumerate(extra.T):
            date = ref + dt
            proposal = report(ok, date)
            if any(
                proposal[k]["large"]
                or proposal[k]["mae"] > 0.28
                or proposal[k]["hit"] < 0.9 * proposal[k]["n"]
                for k in ["all", "slow"]
            ):
                continue
            full = report(admitted | ok, np.where(ok, date, est))
            if any(
                full[k]["mae"] > before[k]["mae"]
                or full[k]["hit"] * before[k]["n"] < before[k]["hit"] * full[k]["n"]
                for k in ["all", "slow"]
            ):
                continue
            feasible += 1
            slowhit = proposal["slow"]
            score = (
                slowhit["hit"]
                - 4 * (slowhit["n"] - slowhit["hit"])
                - 1.6 * slowhit["mae"] * slowhit["n"]
            )
            if score > best:
                choice.update(thresholds=list(param), extra=j)
                best = score
    keep, date, more, _ = decide(a, c, z, clock, center, choice)
    return dict(
        choice=choice,
        before=before,
        after=report(keep, date),
        extra=report(more, date),
        tried=tried,
        feasible=feasible,
        distinct=len(checked),
        clocks=changes,
        byCampaign={str(k): report(more & (g == k), date) for k in DEV},
    )


if __name__ == "__main__":
    pilot = "--piloto" in sys.argv
    a = dict(np.load(LAST / "ajuste.npz"))
    cc = np.load(T / "oof254.npy")
    data = np.load(T / ("piloto.npz" if pilot else "gpu.npz"))
    log = calibrate(a, cc, **dict(data))
    if not pilot:
        write(ROOT / "Regla256.json", log["choice"])
        write(ROOT / "Desarrollo256.json", log)
    else:
        write(T / "Piloto.json", log)
    print(log["choice"], log["feasible"], log["distinct"], log["after"], log["extra"])
