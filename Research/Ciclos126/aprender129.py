"""Selección histórica. FIT fuera de banco para las cabezas lineales, CAL y DEV como desarrollo."""

from bancos126 import FIT, CAL, DEV, joined, ROOT, write, inputs
from puerta127 import observe, fit_group, targets, score
from motor129 import (
    features,
    clocks,
    date,
    clock_inputs,
    yes,
    margin,
    choose,
    emit,
    run,
)
import numpy as np
import sys, soporte129
from motor129 import blend


def block(keys, policy, new):
    r, p, u, w, groups = joined(keys, new)
    a, b, _, start = inputs(r)
    a, b = yes(a), yes(b)
    t, ok = targets(r)
    f = features(p, u, w)
    x = observe(p, u, w)
    seed, xx, near = clock_inputs(p, u, w)
    if keys == FIT:
        policy["models"], s = fit_group(x, ok, groups)
        policy["support"], second = soporte129.train(x, f, ok, groups)
        cm = []
        z = {}
        for k in np.unique(groups):
            hold = groups == k
            m = clocks(seed, xx, t, ok & ~hold)
            cm.append(m)
            for code, arr in date(seed[hold], xx[hold], near[hold], [m]).items():
                z.setdefault(code, np.zeros(len(r)))[hold] = arr
        policy["clocks"] = cm
    else:
        s = score(x, policy["models"])
        second = soporte129.second(x, f, policy["support"])
        z = date(seed, xx, near, policy["clocks"])
    assert np.isfinite(s).all()
    z = blend(z, inputs(r)[1])
    return r, a, b, t, ok, start, s, f, z, second


def combine(block, w, reliability):
    r, a, b, t, ok, start, s, f, z, second = block
    s = s + w * second + reliability * np.clip(f["quality"], -1.0, 1.0)
    raw = margin(a, b, f, s)
    return r, a, b, t, ok, start, s, f, z, float(raw[~ok & ~(a | b)].max())


def stats(delta):
    return dict(
        n=len(delta),
        mae=float(abs(delta).mean()) if len(delta) else None,
        bias=float(delta.mean()) if len(delta) else None,
        hit=int((abs(delta) < 0.5).sum()),
        large=int((abs(delta) >= 1.0).sum()),
    )


def summarize(args, cut):
    r, a, b, t, ok, start, s, f, z, worst = args
    g = choose(a, b, f, s, cut)
    allow = g["admitted"]
    flips = {}
    for value in [0.5, 3.999, 4.001, 5.799, 5.801, 7.699, 7.701, 9.75]:
        frozen = emit(start, allow, np.full(len(r), value))
        flips[str(value)] = int((yes(frozen) ^ allow).sum())
    assert not any(flips.values())

    def measure(use, dates):
        good = use & ok
        mid = good & (t >= 6) & (t < 8)
        e = dates - t
        return dict(
            valid=stats(e[good]),
            middle=stats(e[mid]),
            fp=int((use & ~ok).sum()),
            new=int((use & ~ok & ~(a & b)).sum()),
        )

    comparison = {}
    for reader in ["origin", "anchor", "candidate"]:
        e = [row[reader] for row in r]
        comparison[reader] = measure(
            yes(e), np.array([i["t90"] if i else 0 for i in e])
        )
    for name, dates in z.items():
        comparison[name] = measure(allow, dates.clip(0.5, 9.75))
    return dict(n=len(r), worst=worst, flips=flips, comparison=comparison)


def train(new):
    policy = {}
    blocks = [block(g, policy, new) for g in [FIT, CAL, DEV]]
    trials = []
    for w in [0.0, 0.35, 0.75, 1.5]:
        for reliability in [0.0, 0.5, 1.0]:
            test = [combine(b, w, reliability) for b in blocks]
            cut = max(b[-1] for b in test[:2]) + 0.15
            results = [summarize(b, cut) for b in test]
            val = [a["comparison"]["broad"] for a in results]
            utility = sum(
                -1000 * z["new"]
                + z["valid"]["hit"]
                - z["valid"]["large"] * 3
                + 4 * z["middle"]["hit"]
                - 3 * z["middle"]["large"]
                for z in val
            )
            print(
                w, utility, [(z["valid"]["n"], z["middle"]["n"], z["new"]) for z in val]
            )
            trials.append(
                dict(
                    reliability=reliability,
                    utility=utility,
                    weight=w,
                    results=results,
                    cut=cut,
                )
            )
    winner = max(trials, key=lambda z: z["utility"])
    policy["weight"] = winner["weight"]
    policy["reliability"] = winner["reliability"]
    blocks = [combine(b, winner["weight"], winner["reliability"]) for b in blocks]
    cut = winner["cut"]
    policy["cut"] = cut
    result = [summarize(b, cut) for b in blocks]

    def loss(m):
        def term(v):
            return (
                v["mae"]
                + 0.35 * abs(v["bias"])
                + (0.45 * (v["n"] - v["hit"]) + 0.8 * v["large"]) / v["n"]
            )

        return sum(
            0.55 * term(z["comparison"][m]["middle"])
            + 0.45 * term(z["comparison"][m]["valid"])
            for z in result
        )

    losses = {key: loss(key) for key in blocks[0][8]}
    policy["clock"] = min(losses, key=losses.get)
    info = dict(
        trials=trials,
        weight=winner["weight"],
        loss=losses,
        cut=cut,
        clock=policy["clock"],
        results=result,
    )
    print(losses, policy["clock"], cut)
    for z in result:
        for k in ["anchor", "candidate", policy["clock"]]:
            v = z["comparison"][k]
            print(
                k,
                "valid",
                v["valid"]["n"],
                "hit",
                v["valid"]["hit"],
                "fp",
                v["fp"],
                v["new"],
                "mid",
                v["middle"],
                flush=True,
            )
    if new:
        write(ROOT / "r130/Politica.json", policy)
        write(ROOT / "r129/Comparacion.json", info)
    else:
        write(ROOT / "r127/Sin128.json", info)
        write(ROOT / "r127/Testigo.json", policy)


if __name__ == "__main__":
    train("--sin128" not in sys.argv)
