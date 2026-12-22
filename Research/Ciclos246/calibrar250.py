"""Elegir entre relojes y márgenes sobre campañas de desarrollo completas."""

import itertools, sys
import numpy as np
from rutas246 import T, ROOT, write, DEV
from regla250 import allowed, quality, times, measures, decide


def metrics(t, mask, estimate):
    use = mask & np.isfinite(t)
    e = abs(t[use] - estimate[use])
    return dict(
        n=len(e),
        hit=int((e < 0.5).sum()),
        large=int((e >= 1).sum()),
        mae=float(e.mean()) if len(e) else None,
        fp=int((mask & ~use).sum()),
    )


def calibrate(a):
    t = a["target"]
    slow = (t >= 6) & (t < 8)
    fast = t < 3
    g = a["g"]
    prior = a["t"]
    old = a["admitted"]

    def report(ok, when):
        return {
            k: metrics(t, ok & ids, when)
            for k, ids in [
                ("all", np.ones(len(t), bool)),
                ("slow", slow),
                ("fast", fast),
            ]
        }

    base = report(old, prior)
    best = 0
    chosen = (0, 0.0)
    corrections = []
    common, other = times(a)
    for j, w in itertools.product([1, 2, 3], [0.2, 0.4, 0.7, 1.0]):
        now = prior + w * common[:, j]
        e = report(old, now)
        corrections.append([j, w, e])
        if any(
            e[k]["hit"] < base[k]["hit"] or e[k]["large"] > base[k]["large"] for k in e
        ):
            continue
        if any(e[k]["mae"] > base[k]["mae"] for k in ["slow", "all"]):
            continue
        value = sum(
            b * (e[k]["hit"] - base[k]["hit"] + 500 * (base[k]["mae"] - e[k]["mae"]))
            for k, b in [("slow", 2), ("all", 1)]
        )
        if value > best:
            chosen = j, w
            best = value
    rule = dict(
        thresholds=[50, 50, 50, 0, 0], clock=chosen[0], weight=chosen[1], extra=0
    )
    stats = measures(a)
    keep = allowed(a, stats)
    loose = allowed(a, stats, 0.25)
    best = 0
    tried = feasible = 0
    # No elegir un rango de tiempo simulado. Las mismas puertas se aplican a todo el banco.
    general = itertools.product(
        [2.7, 3.25, 3.8],
        [0.20, 0.60, 0.95, 1.20],
        [-1.0, -0.05, 0.20],
        [0.32, 0.37, 0.44],
        [0.38, 0.6, 0.85],
    )
    slow_branch = itertools.product(
        [2.5, 3.0], [-0.25, 0.35], [1.0, 1.25, 1.5], [0.40, 0.50], [0.60, 0.85]
    )
    for param in itertools.chain(general, slow_branch):
        tried += 1
        ok = keep & quality(a, stats, param)
        if (ok & slow).sum() < 3 or len(np.unique(g[ok & slow])) < 2:
            continue
        if (loose & quality(a, stats, param, 0.25) & ~np.isfinite(t)).any():
            continue
        for j in range(other.shape[1]):
            u = prior + other[:, j]
            e = report(ok, u)
            if any(
                e[k]["large"] or e[k]["mae"] > 0.245 or e[k]["hit"] < 0.90 * e[k]["n"]
                for k in ["all", "slow"]
            ):
                continue
            feasible += 1
            score = sum(
                (v["hit"] - 5 * (v["n"] - v["hit"]) - 2 * v["mae"] * v["n"]) * b
                for v, b in [(e["all"], 0.5), (e["slow"], 1)]
            )
            if score > best:
                best = score
                rule.update(thresholds=list(param), extra=j)
    take, when, add, _ = decide(a, rule)
    return rule, dict(
        before=base,
        after=report(take, when),
        extra=report(add, when),
        clocks=corrections,
        choice=rule,
        byGroup={str(k): report(add & (g == k), when) for k in DEV},
        tried=tried,
        feasible=feasible,
    )


if __name__ == "__main__":
    pilot = "--piloto" in sys.argv
    a = dict(np.load(T / ("piloto.npz" if pilot else "ajuste.npz")))
    best, log = calibrate(a)
    if not pilot:
        write(ROOT / "Regla250.json", best)
        write(ROOT / "Desarrollo250.json", log)
    print(best, log["feasible"], log["after"], log["extra"])
