"""Exclusión de una campaña por turno para entrenar el selector de investigación."""

from optica225 import design, train, forecast, qualify, confidence, decide, timing
from tiempo226 import basis, learn, shift
from rutas222 import DEV, ROOT, T, LAST, write
from reloj178 import counts
import numpy as np


def choose(d):
    t, g, b, c, when, t2 = (d[k] for k in ["t", "g", "b", "c", "when", "t2"])
    a = design(*(d[k] for k in ["x", "net", "when", "s", "clocks", "z"]))
    pos = np.isfinite(t)
    assert not ((b | c) & ~pos).any()
    model = train(a, t, np.ones(len(t), bool))
    full = forecast(a, model)
    cv = np.zeros_like(full)
    x = basis(a, d["s"], d["clocks"], t2)
    clock = learn(x, t, when, b)
    correction = np.zeros(len(t))
    for k in DEV:
        correction[g == k] = shift(x[g == k], learn(x, t, when, b & (g != k)))
        mask = g == k
        cv[mask] = forecast(a, train(a, t, ~mask))[mask]
    vals = [cv, full]

    def utility(date):
        e = abs(t - date)
        return 1 - 5 * (e >= 0.5) - 14 * (e >= 1) - np.nan_to_num(e)

    old = utility(when) * b
    checks = np.array([g == k for k in DEV] + [t < 3, (t >= 6) & (t < 8)], float)
    dates = []
    for w, prev in [
        (0, 0),
        (0, 1),
        (0.15, 0),
        (0.30, 0),
        (0.5, 0),
        (0.15, 0.75),
        (0.3, 0.5),
        (0.45, 0.5),
    ]:
        for alpha in [0.0, 1.0]:
            rule = dict(w=w, prev=prev, correction=alpha)
            benefits = np.stack(
                [utility(timing(a, t2, rule, e)) for e in (correction, shift(x, clock))]
            )
            dates.append((rule, benefits))
    best = -np.inf
    tested = 0
    for low in (1.5, 2.5, 3.5):
        for raw in (0.0, 0.5, 1.0):
            for delta in (0.35, 0.60, 0.90):
                for hit in (0.65, 1.0, 1.4, 1.65, 2.0):
                    for veto in (0.0, 2.0, 3.0):
                        r = dict(low=low, raw=raw, delta=delta, hit=hit, veto=veto)
                        peak = max(
                            float(
                                confidence(a, u)[~pos & qualify(a, u, r)].max(initial=0)
                            )
                            for u in vals
                        )
                        r["bound"] = max(3.75, peak + 1.0)
                        take = np.stack([decide(a, b, u, r) for u in vals])
                        assert not (take & ~pos).any()
                        for config, benefit in dates:
                            tested += 1
                            change = take * benefit - old
                            gaps = checks @ change.T
                            score = np.min(
                                change.sum(1)
                                + 0.40 * (take.sum(1) - b.sum())
                                + 1.5 * np.minimum(gaps[:4].min(0), 0)
                                + np.minimum(gaps[4:], 0).sum(0)
                            )
                            if score > best:
                                best = score
                                rule = dict(r, **config)
    result = dict(
        rule=rule,
        utility=float(best),
        tested=tested,
        reference=counts(t, b, when),
        prior=counts(t, c, t2),
    )
    for key, u in zip(["cv", "refit"], vals):
        date = timing(a, t2, rule, correction if key == "cv" else shift(x, clock))
        m = decide(a, b, u, rule)
        result[key] = dict(
            total=counts(t, m, date),
            gained=counts(t, m & ~b, date),
            lost=counts(t, b & ~m, when),
            fast=counts(t, m & (t < 3), date),
            slow=counts(t, m & (t >= 6) & (t < 8), date),
            groups={str(k): counts(t, m & (g == k), date) for k in DEV},
        )
    return dict(model=model, rule=rule, clock=clock), result


if __name__ == "__main__":
    import sys

    smoke = "--ensayo" in sys.argv
    d = dict(np.load(T / ("base.npz" if smoke else "dev.npz")))
    if smoke:
        d["net"] = np.concatenate([np.load(LAST / f"pred{k}.npz")["z"] for k in DEV])
    p, report = choose(d)
    print(report)
    if not smoke:
        write(ROOT / "Politica226.json", p)
        write(ROOT / "Desarrollo226.json", report)
