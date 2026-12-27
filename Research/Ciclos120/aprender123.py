"""Contrastes de desarrollo por banco. Ningún acceso a los bancos nuevos."""

from bancos120 import FIT, CAL, DEV, ROOT, CACHE, folder, load_np, read, write
from fusion123 import MODES, inputs, train, probabilities, sigmoid
from lector123 import advise, decide
import numpy as np


def batch(keys):
    assert all(k in FIT + CAL + DEV for k in keys)
    groups = []
    rows = []
    v = []
    u = []
    for i, k in enumerate(keys):
        dest = folder(k)
        rr = [r for r in read(dest / "rows.json") if r["idx"] is not None]
        rows.extend(rr)
        groups.extend([i] * len(rr))
        v.append(load_np(dest / "prev.npz"))
        u.append(load_np(dest / "122.npz"))

    def merge(d):
        return {k: np.concatenate([m[k] for m in d]) for k in d[0]}

    assert len(set(r["key"] for r in rows)) == len(rows)
    return rows, merge(v), merge(u), np.array(groups)


def targets(rows):
    t = np.array([r["T"] or -1 for r in rows])
    ends = np.array([r["onset"] - r["start"] + 9.9 for r in rows])
    return t, (t > 0) & (ends >= t)


def meta(rows):
    return tuple(
        [[r[k] for r in rows] for k in ("origin", "anchor", "prev")]
        + [np.array([r["onset"] for r in rows])]
    )


def validate(batch, mode):
    rows, p, u, banks = batch
    t, ok = targets(rows)
    seed, x, b = inputs(p, u, mode)
    models = []
    results = {}
    for k in np.unique(banks):
        ix = banks != k
        model = train(x[ix], b[ix], seed[ix], t[ix], ok[ix])
        models.append(model)
        pred = probabilities([model], seed[~ix], x[~ix], b[~ix])
        for j in pred:
            results.setdefault(j, np.zeros(len(rows)))[~ix] = pred[j]
    return models, results


def summary(z, g, t, ok):
    def eval_when(ix):
        a = {}
        for k in ["base", "general", "when"]:
            e = abs(t[ix] - z[k][ix])
            a[k] = dict(
                mae=float(e.mean()),
                hit=int((e < 0.5).sum()),
                severe=int((e >= 1).sum()),
            )
        return dict(n=int(ix.sum()), **a)

    # A igual número de propuestas, sin filtro que oculte errores en la fecha.
    def top(k):
        ix = np.argsort(-g["rank"])[:k]
        return dict(
            n=k,
            fp=int((~ok[ix]).sum()),
            hit=int((abs(t[ix] - z["when"][ix]) < 0.5).sum()),
        )

    return dict(
        all=eval_when(ok),
        slow=eval_when(ok & (t >= 6)),
        brier=float(((sigmoid(z["cross"]) - ok) ** 2).mean()),
        best5=top(len(t) // 20),
        best10=top(len(t) // 10),
    )


def cuts(z, g, neg):
    # Por banda estimada, peor control elegible más un margen global.
    return np.array(
        [
            g["rank"][neg & g["credible"] & (g["tier"] == j)].max(initial=0)
            for j in range(4)
        ]
    )


def derive(mode, batches):
    models, oof = validate(batches[0], mode)
    metrics = []
    preds = []
    for j, (rr, p, u, groups) in enumerate(batches):
        t, ok = targets(rr)
        z = oof if j == 0 else probabilities(models, *inputs(p, u, mode))
        g = advise(p, u, z)
        cap = cuts(z, g, ~ok)
        metrics.append(dict(summary=summary(z, g, t, ok), cut=cap.tolist()))
        preds.append((z, g))
    return models, preds, metrics


def main():
    batches = [batch(keys) for keys in [FIT, CAL, DEV]]
    groups = [{r["seed"] for r in b[0]} for b in batches]
    assert sum(map(len, groups)) == len(set.union(*groups))
    all_stats = {}
    for mode in MODES:
        models, preds, metrics = derive(mode, batches)
        write(CACHE / f"{mode}.json", models)
        for i, (z, g) in enumerate(preds):
            np.savez(CACHE / f"{mode}{i}.npz", **z, **g)
        all_stats[mode] = metrics
        print(
            mode,
            [
                (
                    round(v["summary"]["brier"], 5),
                    round(v["summary"]["slow"]["when"]["mae"], 3),
                    v["summary"]["best10"]["fp"],
                )
                for v in metrics
            ],
            flush=True,
        )
    write(ROOT / "r123/Contrastes.json", all_stats)


if __name__ == "__main__":
    main()
