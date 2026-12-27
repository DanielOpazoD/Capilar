"""Ajuste de la decisión en 149, 155, 161. El estrato 167 solo fija intervalos."""

import numpy as np

from senal326 import BUILD, evidence, optical

DEV = BUILD / "desarrollo.npz"


def generate():
    from desarrollo315 import dev

    a, _, _, _, hands, _, _, _, _, route = dev()
    n = len(hands)
    z = optical(dict(a, geom=np.ones(n, bool), start=np.zeros(n)))
    obs = evidence(z)
    np.savez(
        DEV, **obs, light=route == "iluminación", y=a["target"], g=a["g"], hands=hands
    )


def data():
    with np.load(DEV, allow_pickle=False) as f:
        d = dict(f)
    y, g, h = (d.pop(k) for k in ("y", "g", "hands"))
    assert set(g) == {149, 155, 161, 167}
    assert sum(len(set(h[g == j])) for j in set(g)) == len(set(h))
    return d, y, g, h


def compare():
    z, y, g, _ = data()
    yes = np.isfinite(y)
    use = ~z["admitted"].astype(bool) & (g != 167)
    eligible = (
        use & z["available"].astype(bool) & (z["clock"] > 5.5) & (z["clock"] < 7.6)
    )
    for name, w in [("positivos", yes), ("controles", ~yes)]:
        q = eligible & w
        print(name, q.sum())
        for k in [
            "p",
            "floor",
            "lateP",
            "quality",
            "confidence",
            "q90",
            "sd",
            "risk8",
            "shortfall",
            "lossP",
            "lossLate",
            "t",
            "oldlow",
            "low",
            "stop",
        ]:
            print(k, np.quantile(z[k][q], [0.1, 0.5, 0.9, 0.99, 1]).round(3))
    for thresh in [0.9, 0.95, 0.975, 0.99]:
        mask = (
            eligible
            & (z["p"] >= thresh)
            & (z["lateP"] > 0.8)
            & (z["risk8"] < 0.10)
            & (z["lossP"] > 0.10)
        )
        for q90 in [0.50, 0.65, 0.85, 1.2]:
            m = mask & (z["q90"] < q90)
            x = m & yes
            e = abs(y[x] - z["clock"][x])
            print(
                thresh,
                q90,
                x.sum(),
                (m & ~yes).sum(),
                (e < 0.5).sum(),
                (e >= 1).sum(),
                round(e.mean(), 4) if len(e) else None,
            )


if __name__ == "__main__":
    if not DEV.exists():
        generate()
    compare()
