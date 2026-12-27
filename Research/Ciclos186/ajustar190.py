"""Ajuste con exclusión de campañas enteras. El examen no participa en este módulo."""

import numpy as np
from datos186 import W, ROOT, A, DEV, write
from datos180 import prepare
from inferir183 import add
from integrar190 import inputs, fitdate, estimate, trainrisk, scores, choose
from reloj178 import counts


def load():
    a, t, g, rows = prepare()
    add(a, np.concatenate([np.load(A / f"gpu{k}.npy") for k in DEV]))
    keys = []
    z = []
    err = []
    for k in DEV:
        with np.load(W / f"pred{k}.npz") as f:
            keys.extend(f["keys"].tolist())
            z.append(f["z"])
            err.append(f["err"])
    assert keys == [r["key"] for r in rows]
    return a, t, g, np.concatenate(z), np.concatenate(err)


def utility(q):
    return (
        q["hit"]
        - 2 * (q["valid"] - q["hit"])
        - 7 * q["large"]
        - (q["mae"] or 0) * q["valid"]
    )


def fit(a, t, g, z, err):
    d = inputs(a, z, err)
    keep = d["keep"]
    allrows = np.ones(len(t), bool)
    out = {
        "reference178": counts(t, a["take"], a["t178"]),
        "base": counts(t, keep, d["ref"]),
    }
    assert not out["base"]["fp"]
    candidates = []
    for reg in (0, 35, 140, 560, 2240, 8960):
        dates = np.zeros_like(t)
        for k in DEV:
            model = fitdate(d, t, g != k, reg)
            dates[g == k] = estimate(d, model)[g == k]
        stats = counts(t, keep, dates)
        candidates.append((utility(stats), reg, stats, dates))
    _, reg, stats, dates = max(candidates, key=lambda c: c[0])
    policy = {"clock": fitdate(d, t, allrows, reg)}
    out["clocks"] = [dict(reg=r, **s) for _, r, s, _ in candidates]
    out["reg"] = reg
    # Para cada campaña excluida, las etiquetas de exactitud del clasificador se
    # calculan con un reloj entrenado sin esa campaña.
    s = np.zeros((len(t), 3))
    for k in DEV:
        sel = g != k
        train_dates = estimate(d, fitdate(d, t, sel, reg))
        s[~sel] = scores(d, trainrisk(d, t, sel, train_dates))[~sel]
    final = estimate(d, policy["clock"])
    policy["risk"] = trainrisk(d, t, allrows, final)
    full = scores(d, policy["risk"])
    results = []
    for acc in (0.4, 0.9, 1.4, 1.9):
        for guard in (1.0, 0.025, 0.01, 0.005):
            for tail in (1.8, 2.5, 3.2):
                cut = [3.0, acc, tail, guard]
                for sc in [s, full]:
                    negatives = choose(
                        d, sc, cut=[-1e6, acc, tail, guard]
                    ) & ~np.isfinite(t)
                    cut[0] = max(cut[0], float(sc[negatives, 0].max(initial=0)) + 0.55)
                q = counts(t, choose(d, s, cut) & ~keep, dates)
                r = counts(t, choose(d, full, cut) & ~keep, final)
                assert not q["fp"] and not r["fp"]
                results.append(dict(cut=cut, excluded=q, refit=r, utility=utility(q)))
    best = max(results, key=lambda c: c["utility"])
    policy["cut"] = best["cut"] if best["utility"] > 0 else [1e6] * 3 + [0.0]
    select = keep | choose(d, s, policy["cut"])
    out.update(
        candidates=results,
        selected=policy["cut"],
        crossfit=counts(t, select, dates),
        byCampaign={k: counts(t, select & (g == k), dates) for k in DEV},
    )
    return policy, out


if __name__ == "__main__":
    model, report = fit(*load())
    write(ROOT / "Politica.json", model)
    write(ROOT / "Desarrollo.json", report)
    print(report["base"], report["clocks"], report["selected"], report["crossfit"])
