"""Regla de lectura de una sola secuencia. No consulta los datos experimentales."""

from statistics import median

INPUTS = (
    "valid",
    "final",
    "net",
    "time435",
    "time438",
    "median",
    "quality",
    "lost434",
    "loss417",
    "cross438",
    "cross432",
    "gapEnd",
    "cross433",
    "cross441",
    "late438",
    "late435",
    "origin",
)


def reader(row, threshold=0.75, weight=0.5, veto=0.5):
    r = {k: row[k] for k in INPUTS}
    return decide(r, threshold, weight, veto)


def decide(r, threshold, weight, veto):
    if not r["valid"]:
        return None, "sin seguimiento"
    prior = r["final"]
    net = r["net"]
    if prior:
        if net["cross"] < veto or net["end"] < veto:
            return None, "cruce insuficiente"
        if prior["side"] == 1:
            return prior, "prolongado previo"
        t = prior["t"]
        if not weight:
            return prior, "cifra previa"
        guide = median(
            [net["trace"], net["time"], r["time435"], r["time438"], r["median"]]
        )
        delta = max(-0.6, min(0.6, guide - t))
        point = t + weight * delta
        if 0 < point < 8:
            return dict(
                prior, t=point, at=max(prior["at"], r["origin"] + 9.9)
            ), "consenso temporal"
        return prior, "frontera protegida"
    if r["quality"] < 0.10 or r["lost434"] > 0.2 or r["loss417"] > 0.50:
        return None, "seguimiento incierto"
    if (
        min(net["cross"], net["end"], r["cross438"], r["cross432"]) < threshold
        or r["gapEnd"] >= -2
        or r["cross433"] < 0.7
        or r["cross441"] < 0.75
    ):
        return None, "cruce sin corroborar"
    if (
        net["gain"] < 0.65
        or max(net["long"], r["late438"], r["late435"]) > 0.40
        or r["median"] >= 8
    ):
        return None, "progreso o lado inciertos"
    times = (net["time"], net["trace"], r["time435"], r["median"])
    if max(times) - min(times) > 0.50:
        return None, "tiempos discordantes"
    t = median(times)
    if not 5 <= t < 7.8:
        return None, "fuera de la ventana"
    return {"side": -1, "at": r["origin"] + 9.90, "t": t}, "cruce multiumbral"
