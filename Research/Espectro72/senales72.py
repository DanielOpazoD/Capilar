"""Separar la evidencia óptica de la posición de los relojes."""

import numpy as np
from espectro71 import coherent
from politica71 import evidence, measures


def describe(v, s, q, h):
    a = measures(v, s, q)
    a.update(contrast=evidence(a), color=coherent(q["spectrum"]), **q["spectrum"])
    a.update(
        visible=v["visible"],
        support=v["support"],
        stable=v["stable"],
        clip=v["clip"],
        delta=abs(v["delta"]),
        regions=v["regions"],
        drop=v["drop"],
        initial=min(s["sample"]["first"][:3]),
        count=q["changeRegions"][3],
    )
    if h is None:
        return a
    z, d, t, m = (np.array(h[k]) for k in ("z", "d", "t", "m"))
    med = np.median(t[:, :, 1], 0)
    for j, k in enumerate(("rb", "green", "rgb")):
        votes = z[:, j]
        a[k] = float(0.75 * votes.mean() + 0.25 * votes.min())
        a[k + "Weak"] = float(votes.min())
        a[k + "T"] = float(med[j])
        a[k + "D"] = float(np.median(d[:, j, 1]))
        a[k + "Sup"] = float(np.median(d[:, j, 2]))
        a[k + "M"] = float(np.median(m[:, j, 1]))
    a["width"] = float(np.ptp(med))
    a["gap"] = float(np.median(t[:, :, 0], 0).max() - np.median(t[:, :, 2], 0).min())
    a["time"] = float(np.median([a["t"], a["legacy"], *med]))
    a["delay"] = float(abs(a["time"] - a["t90"]))
    return a
