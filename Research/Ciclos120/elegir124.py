"""Elegir la regla de lectura con bancos anteriores. No utiliza ninguna mano del 125."""

from aprender123 import *
from lector123 import count
import itertools


def load_group(keys):
    return [
        r for k in keys for r in read(folder(k) / "rows.json") if r["idx"] is not None
    ]


def baseline(rr, name):
    return np.array([r[name]["t90"] if r[name] else -1 for r in rr])


def vector(rr):
    t, ok = targets(rr)
    a, b = baseline(rr, "anchor"), baseline(rr, "origin")
    before = baseline(rr, "prev")
    t0 = np.array([r["prev"]["onset"] if r["prev"] else r["onset"] for r in rr])
    return dict(
        t=t,
        ok=ok,
        origin=b,
        anchor=a,
        prev=before,
        shift=np.array([r["onset"] for r in rr]) - t0,
        both=(a > 0) & (b > 0),
    )


def assess(q, dates):
    t = q["t"]
    valid = (dates > 0) & q["ok"]
    fp = (dates > 0) & ~q["ok"]
    err = abs(dates - t)

    def stats(use):
        mask = valid & use
        return dict(
            valid=int(mask.sum()),
            hit=int((mask & (err < 0.5)).sum()),
            large=int((mask & (err >= 1)).sum()),
            mae=float(err[mask].mean()) if mask.any() else None,
        )

    return dict(
        all=stats(t > 0),
        slow=stats(t >= 6),
        fp=int(fp.sum()),
        new=int((fp & ~q["both"]).sum()),
    )


def direct(q, u, pol):
    # Forma vectorizada que se contrasta con la política individual antes del cierre.
    old = q["prev"] > 0
    veto = old & (
        (~q["both"] & (u["consensus"] < pol["support"]))
        | (u["consensus"] < pol["floor"])
    )
    opening = ~old & u["credible"] & (u["rank"] > np.array(pol["cuts"])[u["tier"]])
    change = u["when"] + q["shift"] - q["prev"]
    alpha = np.where(q["prev"] >= 5.5, pol["lateBlend"], pol["blend"])
    date = q["prev"] + np.where(
        abs(change) > 1.5, 0, (alpha * change).clip(-0.38, 0.38)
    )
    return np.where(old & ~veto, date, np.where(opening, u["when"], -1))


def variants(mode):
    cut = read(ROOT / "r123/Contrastes.json")[mode]
    # Ajustar en FIT con predicciones por partición y calibrar sólo en CAL.
    maxima = np.maximum(cut[0]["cut"], cut[1]["cut"])
    for guard, margin, blend, late in itertools.product(
        [0.55, 0.70, 0.80], [0.25, 0.70], [0.0, 0.40, 0.8], [0.0, 0.35, 0.7]
    ):
        yield dict(
            mode=mode,
            cuts=(maxima + margin).tolist(),
            support=guard,
            floor=0.16,
            blend=blend,
            lateBlend=late,
            margin=margin,
        )


def utility(results, prior):
    new = sum(x["new"] for x in results)
    # Prioridad a evitar falsos, después penalizar los errores grandes.
    gain = 0.0
    losses = 0
    for r, b in zip(results, prior):
        for name, w in [("slow", 2), ("all", 1)]:
            a, c = r[name], b[name]
            delta = a["hit"] - c["hit"]
            gain += w * (
                delta
                + 0.15 * (a["valid"] - c["valid"])
                - 2 * (a["large"] - c["large"])
                - 20 * (a["mae"] - c["mae"])
            )
            losses += w * max(0, c["valid"] - a["valid"])
        gain += 1.0 * (b["fp"] - r["fp"])
    return [-new, round(gain - losses, 6)]


def select():
    banks = [load_group(keys) for keys in [FIT, CAL, DEV]]
    groups = [vector(rr) for rr in banks]
    prior = {j: [assess(q, q[j]) for q in groups] for j in ["anchor", "prev"]}
    candidates = []
    for mode in ["clocks", "pooled", "zones"]:
        predictions = [load_np(CACHE / f"{mode}{i}.npz") for i in range(3)]
        for rule in variants(mode):
            results = [
                assess(q, direct(q, u, rule)) for q, u in zip(groups, predictions)
            ]
            candidates.append(
                dict(
                    policy=rule,
                    metrics=results,
                    score=utility(results, prior["anchor"]),
                )
            )
    best = max(candidates, key=lambda r: r["score"])
    p = best["policy"]
    for j, (rr, q) in enumerate(zip(banks, groups)):
        u = load_np(CACHE / f"{p['mode']}{j}.npz")
        actual = decide(*meta(rr), u, u, p)[0]
        np.testing.assert_allclose(
            [e["t90"] if e else -1 for e in actual], direct(q, u, p), rtol=1e-8
        )
    print("previo", prior, flush=True)
    for mode in ["clocks", "pooled", "zones"]:
        a = max(
            (v for v in candidates if v["policy"]["mode"] == mode),
            key=lambda r: r["score"],
        )
        print(mode, a, flush=True)
    write(
        ROOT / "r124/Seleccion.json",
        dict(prior=prior, best=best, candidates=candidates),
    )
    write(
        ROOT / "r124/Politica.json",
        dict(**p, models=read(CACHE / (p["mode"] + ".json"))),
    )


if __name__ == "__main__":
    select()
