"""Indicadores calculados sobre el mismo corte para todas las modalidades."""

import numpy as np

from camara558 import T
from perfiles561 import profiles
from referencia559 import hue, reference


def trace(z, p):
    h = (z[:, :, 59] > 0.5).sum(1) - 1
    valid = z[:, :, 59] > 0.5
    assert (h >= 22).all() and np.array_equal(valid, T[None, :] <= T[h, None])
    ids = np.arange(len(z))

    def val(x, j=0):
        return x[ids, h - j]

    def med(a):
        return np.median(a, axis=1)

    q = val(p)
    focus = q[:, 8:]
    m = med(focus)
    arms = np.stack([med(q[:, j : j + 4]) for j in range(0, 16, 4)], 1)
    terms = dict(
        end=T[h],
        event=m[:, 0],
        hit=m[:, 1],
        clock=m[:, 2],
        level=m[:, 3],
        prior=m[:, 4],
        unc=m[:, 5],
        rate=m[:, 6],
        resid=m[:, 7],
        drift=m[:, 8],
        spread=focus[:, :, 2].std(1),
        disagree=arms[:, :, 2].std(1),
        hitStd=q[:, :, 1].std(1),
        q10=np.quantile(q[:, :, 1], 0.1, axis=1),
    )
    for k in range(4):
        terms[f"arm{k}"] = arms[:, k, 2]
        terms[f"hit{k}"] = arms[:, k, 1]
    for back in (1, 2, 4, 8):
        xx = med(val(p, back)[:, 8:])
        terms[f"change{back}"] = m[:, 2] - xx[:, 2]
        terms[f"past{back}"] = xx[:, 1]
        terms[f"progress{back}"] = m[:, 3] - xx[:, 3]
    # La proyección externa y la supervisada usan fuentes distintas de evidencia.
    learned = med(np.swapaxes(p[:, :, 8:, 8], 1, 2))
    drift = reference(z)
    direct = hue(z[:, :, 36:39])
    shaft = hue(z[:, :, 39:42])
    scene = hue(z[:, :, 42:45])
    w = z[:, :, 45]
    amt = valid.sum(1)

    def mean(a):
        return (a * valid).sum(1) / amt

    terms.update(
        scene=mean(w),
        both=mean(w > 0.15),
        consistency=mean(abs(shaft - scene) * w),
        gap=mean(abs(learned - hue(drift))),
        mass=mean(z[:, :, 51]),
        flow=mean(z[:, :, 52]),
        contact=z[:, 1, 57],
        bleach=z[:, 1, 58],
    )
    colors = {
        "rg": direct,
        "fal": direct - shaft,
        "ref": direct - hue(drift),
        "red": direct - learned,
        "ext": direct - scene,
    }
    for name, x in colors.items():
        if name != "ext":
            a = profiles(x, h)
            for k, field in enumerate(
                (
                    "time",
                    "sd",
                    "map",
                    "odds",
                    "wait",
                    "amp",
                    "noise",
                    "slope",
                    "rise",
                    "err",
                )
            ):
                terms[name + "_" + field] = a[:, k]
        terms[name + "_past"] = val(x, 6) - x[:, 1]
        terms[name + "_pulse"] = val(x) - val(x, 2)
    # Cuántas zonas progresan al final respecto del mismo tejido dos ventanas antes.
    v = z[:, :, :36].reshape(len(z), len(T), 9, 4)
    c = v[:, :, :, 2] - v[:, :, :, 1] - learned[:, :, None]
    a = np.stack([val(c, k) for k in range(7)], 1)
    u = np.stack([val(v[:, :, :, 3], k) for k in range(7)], 1)
    mass = u.min(1)
    slope = a[:, :2].mean(1) - a[:, -2:].mean(1)

    def avg(b):
        return (mass * b).sum(1) / mass.sum(1).clip(0.1)

    terms.update(
        zones=(mass > 0.10).sum(1),
        tail=avg(slope),
        coherence=avg(slope > 0.02),
        opposite=avg(slope < -0.02),
        noise=avg(abs(np.diff(a, n=2, axis=1)).mean(1)),
        dispersal=avg(abs(slope - avg(slope)[:, None])),
    )
    return terms


def good(d):
    supported = np.array(
        [
            m["onset"] >= 0.55
            and m["quality"] >= 4
            and not m["veto"]
            and m["confidence"] >= 0.90
            and m["second"] <= 0.05
            for m in d["m"]
        ]
    )
    return supported & (d["ab"][:, :, 2].sum(1) > 15)


def collect(z, p, d, old):
    ev = trace(z, p)
    ev.update(old)
    ev["tracked"] = good(d)
    return ev
