"""Calibración por máximos de mano. La verdad del simulador nunca entra al lector."""

from bancos120 import ROOT, NEW, DEV, CAL, read, write, folder, load_np, oracle
import numpy as np
import sys


def residuals(k):
    dest = folder(k)
    rr = read(dest / "rows.json")
    u = load_np(dest / "122.npz")
    d, c = oracle(k, rr)
    hand = np.array([r["seed"] for r in rr if r["idx"] is not None])
    t = np.array([r["T"] or -1 for r in rr if r["idx"] is not None])
    assert len(t) == len(u["rgb"]) == len(c) == len(d)
    common = (u["rgb"] - c).reshape(len(c), 38, 13, 3).mean(2)
    unit = u["scale"].reshape(len(c), 38, 13, 3).mean(2)
    norm = dict(
        rgb=abs(u["rgb"] - c) / u["scale"],
        common=abs(common) / unit,
        deficit=abs(u["deficit"] - d) / (0.01 + u["dspread"]),
    )
    return norm, hand, t, d, c, u


def maximum(a):
    return a.reshape(len(a), -1).max(1)


def blocks(values, hands):
    return np.array([max(values[hands == h]) for h in np.unique(hands)])


def conservative(x):
    return float(np.sort(x)[min(len(x) - 1, int(np.ceil(0.9 * (len(x) + 1))) - 1)])


def calibrate():
    parts = {}
    all_hands = set()
    for k in CAL[:4]:
        z, h, *_ = residuals(k)
        assert not set(h) & all_hands
        all_hands.update(h)
        for j, e in z.items():
            parts.setdefault(j, []).append(blocks(maximum(e), h))
    return dict(
        hands=len(all_hands),
        alpha=0.1,
        scales={j: conservative(np.concatenate(v)) for j, v in parts.items()},
    )


def test(k, cal):
    z, h, t, d, c, u = residuals(k)
    boundary = abs(d - 0.1) <= 0.03
    moving = (d[:, -8:-4].mean(1) - d[:, -4:].mean(1)) > 0.02
    early = d[:, 0] < 0.7
    sets = dict(
        slow=t >= 6, active=moving, flat=~moving, lowEarly=early, highEarly=~early
    )
    out = {}
    for j, a in z.items():
        m = cal["scales"][j]
        v = maximum(a) <= m
        bands = {
            g: dict(n=int(ix.sum()), inside=int(v[ix].sum())) for g, ix in sets.items()
        }
        out[j] = dict(
            hands=len(set(h)),
            handInside=int((blocks(maximum(a), h) <= m).sum()),
            profiles=len(t),
            profilesInside=int(v.sum()),
            pointwise=float((a <= m).mean()),
            near90=float((a[boundary] <= m).mean()),
            subsets=bands,
        )
    w = cal["scales"]["deficit"] * (0.01 + u["dspread"])
    sure = (u["deficit"] + w).min(1) < 0.10
    out["widths"] = dict(
        medianRgbLevels=float(np.median(u["scale"]) * 16 * cal["scales"]["rgb"]),
        medianDeficit=float(np.median(w)),
        slowUpperBelow=int((sure & (t >= 6)).sum()),
        apparentControls=int((sure & (t < 0)).sum()),
    )
    return out


def compare(k):
    # Sesgo común absoluto y error de la pendiente de cola en niveles por segundo.
    from contraste121 import colorStats, dependence

    loc = folder(k)
    z, h, t, d, c, u = residuals(k)
    f = np.load(loc / "families.npy")
    out = {}
    for label, color in [("116", np.load(loc / "c116.npy")), ("122", u["rgb"])] + [
        (str(i), f[:, i]) for i in range(4)
    ]:
        e = (color - c).reshape(len(t), 38, 13, 3) * 16
        shift = e.mean(2)
        slope = abs(shift[:, -4:].mean(1) - shift[:, -8:-4].mean(1))
        out[label] = dict(
            rgb=colorStats(color, c, d),
            common=dependence(color, c, d),
            sharedAbs=float(abs(shift[abs(d - 0.1) <= 0.03]).mean()),
            slowSlope=float(slope[t >= 6].mean()),
        )
        if label in ["0", "1", "2", "3"]:
            prob = u["mass"][:, int(label)]
            dates = u["direct"][:, int(label)]
            mask = t >= 6
            out[label].update(
                brier=float(((prob - (t > 0)) ** 2).mean()),
                lateMAE=float(abs(dates[mask] - t[mask]).mean()),
            )
    return out


if __name__ == "__main__":
    final = "--final" in sys.argv
    source = ROOT / "r122/Bandas.json"
    if not final:
        write(source, calibrate())
    cal = read(source)
    result = {}
    for k in NEW if final else DEV:
        q = test(k, cal)
        result[k] = dict(coverage=q, models=compare(k))
        print(
            k,
            cal,
            q["widths"],
            q["rgb"]["handInside"],
            q["deficit"]["handInside"],
            flush=True,
        )
    write(ROOT / ("r125" if final else "r122") / "Color.json", result)
