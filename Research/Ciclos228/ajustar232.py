"""Calibración con campañas de desarrollo agrupadas. Las etiquetas del examen quedan fuera."""

import sys, itertools
from regla232 import guard, safe, rescue, date
from rutas228 import ROOT, T, DEV, write
from reloj178 import counts
import numpy as np


def select(a):
    t, c, g = a["t"], a["c"], a["g"]
    neg = ~np.isfinite(t)
    assert not np.any(c & neg)
    vals = [a["cv"], a["full"]]
    prev = counts(t, c, a["t2"])
    shared = np.where(a["h"], a["date"], a["t2"])
    revised = counts(t, c, shared)
    baseline = dict(reference=prev, shared=revised)
    best = -np.inf
    option = None
    tried = 0
    permitted = 0

    def utility(mask, when):
        err = abs(when[mask] - t[mask])
        if not len(err):
            return 0.0
        if np.any(err >= 1):
            return -1e6
        if revised["mae"] * revised["valid"] + err.sum() > prev["mae"] * (
            prev["valid"] + len(err)
        ):
            return -1e6
        if (revised["hit"] + int((err < 0.5).sum())) * prev["valid"] < prev["hit"] * (
            prev["valid"] + len(err)
        ):
            return -1e6
        return float(len(err) - 6 * (err >= 0.5).sum() - 1.2 * err.sum())

    for hit, wide, spread, error, raw, quality in itertools.product(
        [0.75, 0.8, 0.85, 0.88],
        [0.93, 0.975],
        [0.3, 0.6],
        [0.27, 0.33, 0.4],
        [0.0, 0.5, 1.0],
        [0.65, 1.2, 1.7],
    ):
        r = dict(
            raw=raw,
            quality=quality,
            hit=hit,
            wide=wide,
            spread=spread,
            error=error,
            safety=0.0,
        )
        # El límite de seguridad usa controles elegibles de cada regla junto al filtro físico
        # y una cota mínima fija en todas las configuraciones.
        bound = max(
            float(safe(a, u)[rescue(a, u, r) & neg].max(initial=0)) for u in vals
        )
        r["safety"] = max(3.5, bound + 0.85)
        masks = [~c & rescue(a, u, r) for u in vals]
        assert all(not (m & neg).any() for m in masks)
        for tree, linear, mix in [
            (0, 0, 0),
            (0.75, 0, 0),
            (0, 0.75, 0),
            (0.5, 0.5, 0),
            (0, 0, 0.20),
            (0.5, 0.5, 0.20),
        ]:
            tried += 1
            one = dict(r, tree=tree, linear=linear, mix=mix)
            score = min(utility(mask, date(a, u, one)) for u, mask in zip(vals, masks))
            if score > 0:
                permitted += 1
            if score > best:
                best = score
                option = one
    if best <= 0:
        option["safety"] = 1e6
    for tag, u in zip(["cv", "refit"], vals):
        add = ~c & rescue(a, u, option)
        take = c | add
        clock = date(a, u, option)
        baseline[tag] = dict(
            added=counts(t, add, clock),
            total=counts(t, take, clock),
            groups={str(k): counts(t, add & (g == k), clock) for k in DEV},
        )
    return option, dict(
        **baseline, score=float(best), permitted=permitted, search=tried, rule=option
    )


if __name__ == "__main__":
    smoke = "--ensayo" in sys.argv
    a = dict(np.load(T / ("ensayo.npz" if smoke else "ajuste.npz")))
    policy, summary = select(a)
    print(policy, summary["cv"], summary["refit"])
    if not smoke:
        write(ROOT / "Regla232.json", policy)
        write(ROOT / "Desarrollo232.json", summary)
