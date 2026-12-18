"""Cota unilateral del déficit y banda temporal simultáneas por mano, condicionadas al primer filtro."""

from collections import defaultdict

import numpy as np
from bandas70 import quantile
from lotes71 import table as study

from lotes72 import archive, read


def margins(h):
    # Las tres filas ven el mismo video. Para el déficit, cada lector debe poder certificarlo.
    d = np.array(h["d"])[:, :2, 2]
    t = np.array(h["t"])[:, :, 1]
    return float(d.max()), float(np.median(t))


def calibration():
    predictions = read(archive("71-ajuste"))
    upper = defaultdict(list)
    times = defaultdict(list)
    for r, b, p, y in study("ajuste", with_truth=True):
        h = predictions.get(r["key"])
        if h is None:
            continue
        u, t = margins(h)
        upper[r["seed"]].append(y["d"] - u)
        if y["t"] is not None:
            times[r["seed"]].append(abs(t - y["t"]))
    return dict(
        hands=len(upper),
        crossingHands=len(times),
        level=0.90,
        extra=max(0.0, quantile([max(e) for e in upper.values()])),
        time=quantile([max(e) for e in times.values()]),
    )


def audit(data, cal):
    qualifying = [v for v in data if v["h"]]
    bound = [v for v in qualifying if margins(v["h"])[0] + cal["extra"] < 0.1]
    hits = defaultdict(list)
    for v in qualifying:
        r = v["r"]
        if r["T"] is None:
            continue
        u, t = margins(v["h"])
        hits[r["seed"]].append(abs(t - r["T"] - r["start"] + v["start"]) <= cal["time"])
    return dict(
        eligible=len(qualifying),
        strict=len(bound),
        strictControls=sum(v["r"]["T"] is None for v in bound),
        timedHands=len(hits),
        timeCoveredHands=sum(all(t) for t in hits.values()),
        calibration=cal,
    )
