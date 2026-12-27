"""Un único criterio de selección en campañas de desarrollo y una prueba de márgenes más laxos."""

import sys, itertools
import numpy as np
from rutas240 import LAST, T, ROOT, DEV, write
from regla238 import policy, checks, choose, timing
from regla244 import scores, admit, combine


def stage():
    d = dict(np.load(LAST / "ajuste.npz"))
    z = d["cv"]
    r = policy()[2]
    sel = choose(d, z, checks(d, z), r)
    fixed = np.column_stack([choose(d, z, checks(d, z, i), r) for i in range(3)])
    admit = d["admitted"]
    take = (admit & ~d["c"]) | ((fixed.sum(1) >= 2) & (admit | sel))
    clock = np.where(admit, d["t"], timing(d, z, r))
    return dict(choose=take, clock=clock, admitted=admit, tests=z)


def metrics(t, take, tm):
    p = np.isfinite(t)
    errors = abs(t[take & p] - tm[take & p])
    return dict(
        valid=len(errors),
        hit=int((errors < 0.5).sum()),
        mae=float(errors.mean()) if len(errors) else None,
        large=int((errors >= 1.0).sum()),
        fp=int((take & ~p).sum()),
    )


def select(f):
    p = stage()
    t = f["target"]
    a = p["choose"]
    g = f["g"]
    q = f["cv"]
    z = p["tests"]
    assert len(t) == len(z)
    eligible = ~a & ~p["admitted"]
    s = scores(f, q, z)
    base = metrics(t, a, p["clock"])
    log = dict(agreement=base)
    # Solo se activa un ajuste de tiempos si mejora el error y conserva los aciertos en desarrollo.
    shift = 0
    log["clock"] = {}
    for w in (0, 1):
        _, tm, _, _ = combine(f, q, p, dict(thresholds=[50] * 3, shift=w, rescue=0.0))
        ev = metrics(t, a, tm)
        log["clock"][str(w)] = ev
        if (
            ev["hit"] >= base["hit"]
            and ev["large"] <= base["large"]
            and ev["mae"] < base["mae"] - 0.0005
        ):
            shift = w
    tried = passed = 0
    best = -1e6
    rule = dict(thresholds=[50.0] * 3, shift=shift, rescue=0.0)
    for thresholds in itertools.product(
        [1.8, 2.2, 2.6, 3.0], [0.75, 1.25, 1.75, 2.25], [1.75, 2.0, 2.25, 2.5]
    ):
        tried += 1
        rescue = eligible & admit(f, s, z, thresholds)
        if not rescue.any():
            continue
        margin = eligible & admit(f, s, z, thresholds, 0.16)
        if (margin & ~np.isfinite(t)).any():
            continue
        current = dict(thresholds=list(thresholds), shift=shift, rescue=0.0)
        for mix in (0.0, 0.5):
            current["rescue"] = mix
            take, tm, _, add = combine(f, q, p, current)
            assert np.array_equal(rescue, add)
            ev = metrics(t, rescue, tm)
            # Exigir precisión, evitar una ganancia concentrada en una campaña y tolerar variación de inferencia.
            if ev["large"] or ev["hit"] < 0.93 * ev["valid"] or ev["mae"] > 0.25:
                continue
            stages = len(np.unique(g[rescue]))
            if stages < 2:
                continue
            passed += 1
            value = (
                ev["hit"]
                - 6 * (ev["valid"] - ev["hit"])
                + stages * 0.45
                - 2 * ev["mae"] * ev["valid"]
            )
            if value > best:
                rule = current.copy()
                best = value
    take, tm, _, add = combine(f, q, p, rule)
    log.update(
        tested=tried,
        feasible=passed,
        choice=rule,
        candidate=metrics(t, take, tm),
        new=metrics(t, add, tm),
        campaigns={str(k): metrics(t, add & (g == k), tm) for k in DEV},
    )
    return rule, log


if __name__ == "__main__":
    pilot = "--piloto" in sys.argv
    f = dict(np.load(T / ("aprox.npz" if pilot else "ajuste.npz")))
    policy244, log = select(f)
    if not pilot:
        write(ROOT / "Regla244.json", policy244)
        write(ROOT / "Desarrollo244.json", log)
    print(log)
