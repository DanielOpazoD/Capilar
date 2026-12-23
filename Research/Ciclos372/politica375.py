"""Cambios propuestos en la auditoría anterior a la apertura."""

from politica369 import eligible


def extension(m, p, e):
    return (
        eligible(m, p)
        and m["optical"] >= -1
        and m["rank"] >= 0.70
        and m["coherence"] >= 0.60
        and 5 <= e["clock"] < 7.5
        and e["pmax"] < 0.45
        and e["upper"] <= 0.10
        and (e["strong"] >= 3.5 or e["event"] > 3)
    )


def opening(v, m, p, e):
    if not v and m["valid"] and extension(m, p, e):
        return {"side": -1, "t": e["clock"], "at": m["start"] + 9.9}
    return v


def short(m, p, e, f, a):
    if not (
        eligible(m, p)
        and m["optical"] >= -1
        and m["rank"] >= 0.7
        and m["coherence"] >= 0.6
        and 5 <= e["clock"] < 7.5
        and e["upper"] <= 0.1
    ):
        return False
    return (extension(m, p, e) and a["ev"] > 0 and a["t"] < 7.8) or (
        a["ev"] >= 3
        and a["t"] < 7.5
        and a["p8"] < 0.2
        and e["event"] > 1
        and a["end"] < 0.09
    )


def prolonged(m, p, e, f, a):
    return (
        eligible(m, p)
        and m["rank"] >= 0.7
        and m["coherence"] >= 0.85
        and e["clock"] >= 8
        and a["t"] >= 8
        and e["pmin"] >= 0.70
        and e["strong"] >= 1
        and a["ev"] >= 1
        and a["end"] < 0.1
        and f["joint"] >= 0.5
        and f["drop_min"] > 0.02
    )


def adjust(v, m, e, a):
    t = v["t"]
    if 5.5 <= t < 6 and e["pmax"] > 0.1 and t < e["clock"] < 8:
        t = e["clock"]
    elif 6.5 <= t < 7.5 and e["pmax"] < 0.45 and m["clock"] < t:
        t = max(t - 0.25, (t + m["clock"]) / 2)
    if 5 <= t < 8 and 4.5 <= a["t"] < 8:
        t = 0.70 * t + 0.30 * a["t"]
    return dict(v, t=t)


def decide(v, m, p, e, f, arm="mix"):
    if not m["valid"]:
        return v, "sin seguimiento"
    a = f[arm]
    if not v:
        if prolonged(m, p, e, f, a):
            return {"side": 1, "t": None, "at": m["start"] + 9.9}, "prolongado"
        if short(m, p, e, f, a):
            return {
                "side": -1,
                "t": 0.65 * e["clock"] + 0.35 * a["t"],
                "at": m["start"] + 9.9,
            }, "nueva cifra"
        return None, "sin evidencia suficiente"
    if v["side"] != -1:
        return v, "previa"
    if e["pmin"] >= 0.70 and m["optical"] < -1 and a["t"] >= 8:
        return None, "duración contradictoria"
    adj = adjust(v, m, e, a)
    return adj, "ajuste" if v != adj else "previa"


def evaluate(old, m, p, e, f):
    v = old["revisada"]
    out = dict(old, apertura=opening(v, m, p, e))
    for key, arm in [("mix", "mix"), ("multi", "multi"), ("final", "central")]:
        out[key], reason = decide(v, m, p, e, f, arm)
    return out, reason
