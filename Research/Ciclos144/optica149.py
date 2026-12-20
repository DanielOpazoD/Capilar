"""Auditoría secundaria de referencias sobre las mismas ventanas del examen."""

from bancos144 import ROOT, CACHE, NEW, names, write, load_np, folder
from verificar149 import read, suffix
from referencias144 import merge, optics
from campo144 import truth, profiles
import numpy as np


def metrics(group, err, color, sigma, total, w):
    ix = np.where(group)[0]
    if len(ix) == 0:
        return None
    a = err[ix]
    b = color[ix]
    indices = np.argsort(total[ix].mean(1))
    cuts = np.array_split(indices, min(4, len(ix)))
    return dict(
        n=len(ix),
        mae=np.abs(a).mean((0, 2)).tolist(),
        bias=a.mean((0, 2)).tolist(),
        cleanMAE=np.abs(b).mean((0, 2, 3)).tolist(),
        sigma=sigma[ix].mean((0, 2)).tolist(),
        weights=w[ix].mean((0, 2)).tolist(),
        corr=np.corrcoef(a.mean(2).T).tolist() if len(ix) > 2 else None,
        risk=[
            dict(
                n=len(c),
                u=float(total[ix][c].mean()),
                mae=float(np.abs(a[c, -1]).mean()),
            )
            for c in cuts
        ],
    )


def measure(k):
    bank = names[k]
    rows = [
        r for r in read("Lecturas" + suffix[bank] + ".json") if r["idx"] is not None
    ]
    base, x, *_ = profiles(bank)
    assert [r["key"] for r in rows] == [r["key"] for r in base if r["idx"] is not None]
    t = np.array([r["T"] or -1 for r in rows])
    z = load_np(folder(k) / "146.npz")
    d, c = truth(bank, rows)
    data = load_np(CACHE / "trayectorias" / f"{bank}.npz")
    keys = {v: i for i, v in enumerate(data["keys"])}
    allowed = np.array([bool(data["hasBlanching"][keys[r["key"]]]) for r in rows])
    value, u, w = merge(z, optics(x))
    old = load_np(folder(k) / "140.npz")["level"][:, :2].mean(1)
    a = np.concatenate([z["level"], old[:, None], value[:, None]], 1)
    err = a - d[:, None]
    col = 16 * (z["clean"] - c[:, None])
    assert np.isfinite(err).all() and np.isfinite(col).all()
    groups = dict(
        all=allowed,
        slow=allowed & (t >= 6) & (t < 8),
        controls=allowed & (t < 0),
        near=allowed & (t < 0) & (d.min(1) > 0.1) & (d.min(1) <= 0.11),
    )
    out = {}
    # Decisión en tres muestras finales. Las ventanas se fijan, sin filtrar
    # por resultado, aceptación del lector ni presencia de meseta.
    for label, s in [
        ("terminal", slice(-3, None)),
        ("all", slice(None)),
        ("early", slice(21, 22)),
    ]:
        out[label] = {
            k: metrics(
                m, err[:, :, s], col[:, :, s], z["sigma"][:, :, s], u[:, s], w[:, :, s]
            )
            for k, m in groups.items()
        }
    out["stops"] = {
        k: dict(
            n=int(mask.sum()),
            emissions=sum(bool(r["event"]) for i, r in enumerate(rows) if mask[i]),
        )
        for k, mask in groups.items()
        if k in ["controls", "near"]
    }
    return out


if __name__ == "__main__":
    write(ROOT / "r149/Optica.json", {names[k]: measure(k) for k in NEW})
