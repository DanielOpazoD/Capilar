"""Ajustes sobre el déficit. La asíntota libre no obliga a recuperar el reposo."""

import numpy as np
from cola132 import forecast

HORIZONS = (2, 4, 8)


def free(d, width=12):
    """Mínimos cuadrados acotados en una familia de tasas, sólo con el prefijo."""
    d = np.asarray(d, float)
    n, l = d.shape
    rates = np.array([0.10, 0.25, 0.40, 0.60, 0.90, 1.35, 2.0, 3.0, 5.0])
    xs = np.exp(-np.arange(width)[:, None] * 0.25 * rates)
    out = np.repeat(d[..., None], 3, axis=2)
    floor = d.copy()
    for k in range(4, l):
        y = d[:, max(0, k - width + 1) : k + 1]
        x = xs[: y.shape[1]]
        u = x - x.mean(0)
        v = y - y.mean(1, keepdims=True)
        amp = ((v @ u) / (u * u).sum(0)).clip(0, 1.6)
        base = (y.mean(1, keepdims=True) - amp * x.mean(0)).clip(-0.12, 1.1)
        err = y[:, :, None] - base[:, None, :] - amp[:, None, :] * x[None, :, :]
        score = (err**2).mean(1)
        # Suavizar tasas casi indistinguibles para evitar saltos entre ventanas.
        p = np.exp(-(score - score.min(1, keepdims=True)) / 0.00006)
        p /= p.sum(1, keepdims=True)
        floor[:, k] = (base * p).sum(1)
        for j, h in enumerate(HORIZONS):
            future = base + amp * np.exp(-rates * 0.25 * (len(x) - 1 + h))
            out[:, k, j] = (p * future).sum(1)
    return out, floor


def methods(d, neural):
    return dict(
        hold=np.repeat(d[..., None], 3, 2),
        exp=np.stack([forecast(d, h) for h in HORIZONS], 2),
        free=free(d)[0],
        neural=neural,
    )


def development():
    from bancos138 import prev, read, write, ROOT

    results = {}
    for k in prev.NEW:
        name = prev.names[k]
        series = np.load(prev.CACHE / "trayectorias" / (name + ".npz"))
        lookup = {v: i for i, v in enumerate(series["keys"])}
        tag = {"137": "", "estres": "Estres", "deriva": "Deriva"}[name]
        rows = [
            r
            for r in read(prev.ROOT / "r137" / ("Lecturas" + tag + ".json"))
            if r["idx"] is not None
        ]
        ids = np.array([lookup[r["key"]] for r in rows])
        t = np.array([r["T"] or -1 for r in rows])
        h = np.array([r["seed"] for r in rows])
        q = np.load(prev.folder(k) / "134.npz")["q"]
        pred = methods(q[:, :, 0, 1], q[:, :, 1:, 1])
        seconds = 6.75 + np.array([r["onset"] - r["start"] for r in rows])
        truth = np.array(
            [
                np.interp(u, series["seconds"], series["deficit"][i])
                for i, u in zip(ids, seconds)
            ]
        )
        seen = series["hasBlanching"][ids].astype(bool)
        result = {}
        for g, mask in [
            ("all", seen),
            ("slow", seen & (t >= 6) & (t < 8)),
            ("control", seen & (t < 0)),
        ]:
            subset = np.unique(h[mask])
            diffs = {j: (v[:, 21, 1] - truth) for j, v in pred.items()}
            result[g] = dict(
                hands=len(subset),
                videos=int(mask.sum()),
                mae={
                    j: float(
                        np.mean([abs(e[mask & (h == hand)]).mean() for hand in subset])
                    )
                    for j, e in diffs.items()
                },
                corr=float(
                    np.corrcoef(diffs["neural"][mask], diffs["exp"][mask])[0, 1]
                ),
            )
            print(
                k,
                g,
                [round(100 * x, 2) for x in result[g]["mae"].values()],
                round(result[g]["corr"], 2),
            )
        results[k] = result
    write(ROOT / "r138/Desarrollo.json", results)


if __name__ == "__main__":
    development()
