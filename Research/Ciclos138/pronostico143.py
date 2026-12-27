"""Pronóstico observado en todos los destinos evaluables. Una mano, un voto."""

from bancos138 import ROOT, CACHE, NEW, names, folder, load_np, write
from verificar143 import suffix, read
from proyeccion138 import free, HORIZONS
import numpy as np


def predictions(k):
    z = load_np(folder(k) / "140.npz")
    old = load_np(folder(k) / "134.npz")
    d = z["level"].mean(1)
    return dict(
        hold=np.repeat(d[:, :, None], 3, 2),
        exp=z["exp"].mean(1),
        free=free(d)[0],
        neural=z["neural"].mean(1),
        hybrid=z["hybrid"].mean(1),
        prior=old["q"][:, :, 1:, 1],
    )


def evaluate(k):
    name = names[k]
    rr = [r for r in read("Lecturas" + suffix[name] + ".json") if r["idx"] is not None]
    assert all(r["idx"] == i for i, r in enumerate(rr))
    f = load_np(CACHE / "trayectorias" / (name + ".npz"))
    table = {q: i for i, q in enumerate(f["keys"])}
    ids = [table[r["key"]] for r in rr]
    h = np.array([r["seed"] for r in rr])
    t = np.array([r["T"] or -1 for r in rr])[:, None]
    view = (
        np.array([r["onset"] - r["start"] for r in rr])[:, None]
        + 0.5
        + 0.25 * np.arange(38)
    )
    gt = np.array(
        [np.interp(u, f["seconds"], f["deficit"][i]) for u, i in zip(view, ids)]
    )
    valid = f["hasBlanching"][ids, None].astype(bool)
    series = predictions(k)
    out = {}
    slow = (t >= 6) & (t < 8)
    for j, step in enumerate(HORIZONS):
        current = view[:, :-step]
        target = gt[:, step:]
        allowed = valid & (view[:, step:] <= 10) & (current >= 0)
        fixed = np.arange(38 - step) == 21
        pre = (t > 0) & (current + 0.125 < t)
        tail = (target >= 0) & (target <= 0.1) & (view[:, step:] >= t)
        err = {q: p[:, :-step, j] - target for q, p in series.items()}

        def summary(mask):
            m = mask & allowed
            n = m.sum(1)
            choose = n > 0
            hands, index = np.unique(h[choose], return_inverse=True)
            if not len(hands):
                return dict(hands=0)

            def byhand(x):
                averages = np.where(m, x, 0).sum(1)[choose] / n[choose]
                return np.bincount(index, weights=averages) / np.bincount(index)

            errors = {key: byhand(abs(v)) for key, v in err.items()}
            scores = {k: float(v.mean()) for k, v in errors.items()}
            draws = np.random.default_rng(143).integers(
                len(hands), size=(2000, len(hands))
            )

            def interval(ref):
                return np.quantile(
                    (errors["hybrid"] - errors[ref])[draws].mean(1), [0.025, 0.975]
                ).tolist()

            return dict(
                hands=len(hands),
                clips=int(choose.sum()),
                windows=int(m.sum()),
                mae=scores,
                versus={key: interval(key) for key in ["neural", "exp", "prior"]},
                corr=float(np.corrcoef(err["exp"][m], err["neural"][m])[0, 1]),
            )

        out[str(step / 4)] = {
            key: summary(mask)
            for key, mask in dict(
                all=allowed,
                fixedAll=fixed,
                fixedSlow=fixed & slow,
                fixedControl=fixed & (t < 0),
                before=pre,
                slowBefore=pre & slow,
                slowBeforeIntoTail=pre & tail & slow,
                control=t < 0,
            ).items()
        }
    return out


if __name__ == "__main__":
    write(ROOT / "r143/Pronostico.json", {names[k]: evaluate(k) for k in NEW})
