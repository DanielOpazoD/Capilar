"""Lectura con tres redes de investigación independientes del examen."""

from functools import lru_cache
from datos114 import ROOT, read, deep
from politica import common, stages
from r115.calidad import quality
from r114.cruce import evidence


@lru_cache
def policy():
    return read(ROOT / "r117/Politica.json")


def interpret(a, sat):
    signals = {"common": common(a.v, sat, a.x)}
    for num in [110, 111, 116]:
        signals[num] = deep(num, a)
    graph = signals[110].pop("events")
    ev, why, pred = stages(a.origin, a.anchor, graph, a.start, signals, policy())
    ev["graph"] = graph
    _, _, _, alert, severe = quality(sat)
    evidence116 = evidence(signals[116])
    diag = []
    for i in range(len(a.x)):
        diag.append(
            dict(
                alert=bool(alert[i]),
                severe=bool(severe[i]),
                vote116=float(evidence116[i]),
                shared=float(pred["joint"][i]),
                control=float(pred["risk"][i]),
                quality=float(signals[111]["quality"][i]),
                direct=float(signals[111]["late"][i]),
                peak=float(signals[111]["peak"][i]),
                raw=float(pred["raw"][i]),
                adjusted=float(pred["date"][i]),
            )
        )
    return ev, why, diag, signals
