"""Selección sobre predicciones agrupadas por campaña. No consulta resultados del examen."""

import sys, itertools
import numpy as np
from rutas234 import DEV, ROOT, T, write
from regla238 import checks, choose, timing
from reloj178 import counts


def scores(t, selection, v):
    return (
        counts(t, selection, v)
        if selection.any()
        else dict(valid=0, hit=0, large=0, mae=None, fp=0)
    )


def select(a):
    t = a["target"]
    c = a["c"]
    p = np.isfinite(t)
    z = a["cv"]
    u = checks(a, z)
    baseline = scores(t, c, a["t2"])
    prev = scores(t, a["admitted"], a["t"])
    assert not np.any(c & ~p)
    sets = [(0, 0), (0.25, 0), (0, 0.50), (0, 1.0), (0.25, 0.50)]

    # La corrección se aprende para casos ya admitidos. Evitar elegirla por pocos rescates.
    def clock_score(pair):
        r = dict(linear=pair[0], trees=pair[1], mix=0)
        e = abs(t - timing(a, z, r))
        score = scores(t, c, timing(a, z, r))
        if score["large"] > prev["large"] or score["hit"] < prev["hit"] - 2:
            return -1e5
        # Contrastar magnitud y frecuencia. Penalizar empeoramiento de error en varias campañas.
        multi = sum(
            e[c & (a["g"] == k)].mean()
            > abs(t - a["t"])[c & (a["g"] == k)].mean() + 0.001
            for k in DEV
        )
        return (
            score["hit"] * 0.55
            - 1.25 * e[c].sum()
            - 1.5 * score["large"]
            - 0.25 * multi
        )

    linear, trees = max(sets, key=clock_score)
    best = -1e8
    option = None
    tried = 0
    allowed = 0
    for margin, quality, wide, mae, spread in itertools.product(
        [3.1, 3.4, 3.8],
        [0.73, 0.78, 0.83],
        [0.94, 0.97],
        [0.24, 0.28, 0.32, 0.36],
        [0.30, 0.50, 0.80],
    ):
        r = dict(
            margin=margin,
            quality=quality,
            wide=wide,
            mae=mae,
            spread=spread,
            linear=linear,
            trees=trees,
        )
        sel = choose(a, z, u, r)
        add = sel & ~c
        # Margen de robustez ante pequeñas diferencias de inferencia.
        soft = dict(
            r,
            margin=margin - 0.18,
            quality=quality - 0.025,
            wide=wide - 0.02,
            mae=mae + 0.025,
            spread=spread + 0.05,
        )
        tried += 1
        if (choose(a, z, u, soft) & ~p).any() or not add.any():
            continue
        for mix in (0, 0.25, 0.5):
            v = timing(a, z, dict(r, mix=mix))
            e = abs(v - t)
            if np.any(add & (e >= 1)) or np.mean(e[add] < 0.5) < 0.90:
                continue
            if np.sum(e[sel] >= 1) > prev["large"]:
                continue
            if (
                np.mean(e[sel] < 0.5) < baseline["hit"] / baseline["valid"]
                or e[sel].mean() > baseline["mae"]
            ):
                continue
            if sel.sum() <= c.sum():
                continue
            n = int(add.sum())
            miss = int((e[add] >= 0.5).sum())
            # Preferir un rendimiento distribuido entre campañas.
            breadth = sum((add & (a["g"] == k)).any() for k in DEV)
            value = n - 6 * miss - 1.5 * e[add].sum() + 0.6 * breadth
            allowed += 1
            if value > best:
                best = float(value)
                option = dict(r, mix=mix)
    if option is None:
        option = dict(
            margin=1e6,
            quality=1,
            wide=1,
            mae=0,
            spread=0,
            linear=linear,
            trees=trees,
            mix=0,
        )

    def audit(key):
        z = a[key]
        u = checks(a, z)
        s = choose(a, z, u, option)
        v = timing(a, z, option)
        return dict(
            total=scores(t, s, v),
            rescues=scores(t, s & ~c, v),
            lost=scores(t, c & ~s, a["t2"]),
            campaigns={str(k): scores(t, s & ~c & (a["g"] == k), v) for k in DEV},
        )

    cv = audit("cv")
    # No usar el reajuste para atribuir una mejora. Un FP aquí suspende el rescate.
    if audit("full")["total"]["fp"]:
        option["margin"] = 1e6
        cv = audit("cv")
    return option, dict(
        baseline=baseline,
        prior=prev,
        cv=cv,
        refit=audit("full"),
        grid=tried,
        eligible=allowed,
        policy=option,
    )


if __name__ == "__main__":
    trial = "--ensayo" in sys.argv
    a = dict(np.load(T / ("piloto.npz" if trial else "ajuste.npz")))
    r, z = select(a)
    if not trial:
        write(ROOT / "Regla238.json", r)
        write(ROOT / "Desarrollo238.json", z)
    print(r, z["cv"], z["eligible"])
