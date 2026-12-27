"""Aprender únicamente en las cuatro campañas de desarrollo, excluyéndolas por turnos."""

import numpy as np
from rutas210 import T, DEV, ROOT, A, write
from ajustar196 import load
from ajustar202 import matrix as old
from ajustar208 import matrix as last
from reloj178 import counts
from fusion214 import inputs, design, fit, scores, screen, take, estimate


def matrix(name):
    v = []
    for k in DEV:
        with np.load(T / f"{name}{k}.npz") as f, np.load(A / f"celdas{k}.npz") as a:
            assert f["keys"].tolist() == a["keys"].tolist()
            v.append(f["z"])
    return np.concatenate(v)


def build(test=False):
    a, t, g, z, err, _, nn = load()
    n207 = last("pred")
    n213 = matrix("pred") if not test else n207
    return (
        inputs(
            a,
            z,
            err,
            nn,
            old("pred"),
            old("hz"),
            n207,
            last("spatial"),
            n213,
            matrix("seq"),
        ),
        t,
        g,
    )


def utility(c):
    return (
        c["hit"]
        - 4 * (c["valid"] - c["hit"])
        - 12 * c["large"]
        - (c["mae"] or 0) * c["valid"]
    )


def calibrate(d, t, g):
    data = design(d)
    allrows = np.ones(len(t), bool)
    model = fit(d, t, allrows, data)
    entire = scores(d, model, data)
    cv = np.zeros_like(entire)
    for k in DEV:
        keep = g != k
        cv[~keep] = scores(d, fit(d, t, keep, data), data)[~keep]
    neg = ~np.isfinite(t)
    baseline = counts(t, d["b202"], d["dates"][:, 0])
    recent = counts(t, d["b208"], d["dates"][:, 1])
    assert not baseline["fp"] and not recent["fp"]
    fast = (t < 3) & ~neg
    slow = (t >= 6) & (t < 8) & ~neg

    def report(gate, date):
        return {
            k: counts(t, gate & i, date)
            for k, i in [("all", allrows), ("fast", fast), ("slow", slow)]
        }

    reference = report(d["b202"], d["dates"][:, 0])
    choices = []
    for temp in [0.04, 0.12, 0.32, 1.0]:
        out, acc, wt = estimate(d, cv, temp)
        ref, acc2, _ = estimate(d, entire, temp)
        for hit in [0.7, 1.1, 1.45, 1.8, 2.15]:
            for safe in [1.8, 2.4, 3.0, 3.6]:
                for guard in [0.005, 0.015, 0.04, 0.1]:
                    for veto in [-1e6, 1.6, 2.6]:
                        r = dict(hit=hit, safe=safe, guard=guard, veto=veto)
                        bound = max(
                            float(s[neg & screen(d, a, r), 0].max(initial=0))
                            for s, a in [(cv, acc), (entire, acc2)]
                        )
                        r["cross"] = max(3.35, bound + 0.75)
                        c = take(d, cv, acc, r)
                        f = take(d, entire, acc2, r)
                        assert not (neg & (c | f)).any()
                        x, y = report(c, out), report(f, ref)

                        def score(part):
                            penalty = sum(
                                2 * max(0, reference[k]["hit"] - part[k]["hit"])
                                for k in ["fast", "slow"]
                            )
                            return utility(part["all"]) - penalty

                        value = min(score(x), score(y))
                        choices.append(
                            dict(temperature=temp, rule=r, cv=x, refit=y, utility=value)
                        )
    chosen = max(choices, key=lambda v: v["utility"])
    out, acc, w = estimate(d, cv, chosen["temperature"])
    admit = take(d, cv, acc, chosen["rule"])
    from correccion214 import select, basis, apply

    full, full_acc, _ = estimate(d, entire, chosen["temperature"])
    active = take(d, entire, full_acc, chosen["rule"])
    shift, options = select(d, out, full, t, g, admit, active)
    adjusted = apply(basis(d, full), shift, full)
    activity = {k: counts(t, admit & (g == k), out) for k in DEV}
    report = dict(
        reference=reference,
        recent=recent,
        corrections=options,
        alpha=shift["alpha"],
        after=report(active, adjusted),
        chosen=chosen,
        examined=len(choices),
        groups=activity,
        gained=counts(t, admit & ~d["b202"], out),
        lost=counts(t, d["b202"] & ~admit, d["dates"][:, 0]),
        avgWeights=w[admit].mean(0).tolist(),
    )
    return dict(
        model=model, shift=shift, temperature=chosen["temperature"], rule=chosen["rule"]
    ), report


if __name__ == "__main__":
    import sys

    test = "--ensayo" in sys.argv
    policy, report = calibrate(*build(test))
    print(report, flush=True)
    if not test:
        write(ROOT / "Politica.json", policy)
        write(ROOT / "Desarrollo.json", report)
