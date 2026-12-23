"""Política de laboratorio. El T90 conserva origen y umbral. No censurar a 7,99."""

MODES = (
    "base",
    "mezcla",
    "principal",
    "estricta",
    "reloj",
    "veto",
    "cifras",
    "prudente",
    "abierta",
    "candidato",
)


def evidence(m, p, a, b):
    clock = 0.5 * (a["mean"] + b["mean"])
    plausible = max(a["endWorst"], b["endWorst"])
    finish = 0.5 * (a["event"] + b["event"])
    lower = min(a["least"], b["least"])
    # Escala de trabajo. La combinación no es una probabilidad.
    support = (
        0.6 * lower
        + 0.4 * finish
        + 0.5 * m["signal"]
        + 0.4 * p["finish"]
        + min(0.12 * m["speed"], 0.4)
        - 15 * max(0.0, plausible - 0.08)
    )
    return {
        "clock": clock,
        "strong": support,
        "event": finish,
        "upper": plausible,
        "end": 0.6 * a["end"] + 0.4 * b["end"],
        "low8": min(a["d8min"], b["d8min"]),
        "pmin": min(a["pmin"], b["pmin"]),
        "pmax": max(a["pmax"], b["pmax"]),
        "advance": b["progress"],
        "distance": abs(m["clock"] - clock),
        "high": max(m["clock"], m["t"], p["corrected"]),
    }


def revise(base, m, e):
    if not base or not m["valid"] or base["side"] != -1 or e["clock"] < 5.5:
        return base
    # Se conserva la lectura anterior si el ajuste implicaría afirmar el otro lado.
    w = 0.8 if e["clock"] >= 6.25 else 0.4
    t = w * e["clock"] + (1 - w) * base["t"]
    return dict(base, t=t) if t < 8 else base


def eligible(m, p):
    return m["eligible"] and p["codec"] is not None and not p["loss"]


def allow_short(m, e, wide):
    return (
        5 <= e["clock"] < 7.5
        and e["strong"] > (3 if wide else 4)
        and e["high"] < 7.5
        and e["pmax"] < 0.45
        and m["rank"] >= 0.65
        and m["coherence"] >= 0.60
        and e["upper"] <= 0.10
        and e["distance"] <= 0.95
        and (m["optical"] >= -1 or e["strong"] > 5.5)
    )


def allow_long(m, e, wide):
    return (
        e["low8"] >= (0.10 if wide else 0.105)
        and e["upper"] <= (0.10 if wide else 0.095)
        and e["strong"] >= (1.5 if wide else 2)
        and m["rank"] >= 0.65
        and m["coherence"] >= 0.60
        and e["pmin"] >= (0.50 if wide else 0.55)
        and e["advance"] > 0.025
        and e["clock"] >= 8
    )


def choose(m, p, initial, e, mode):
    value = revise(initial, m, e)
    if not m["valid"]:
        return value, "sin seguimiento"
    if mode == "reloj":
        return value, "ajuste"
    if (
        value
        and max(e["clock"], value["t"] or 8) >= 5
        and e["event"] < 0
        and e["end"] > 0.075
    ):
        return None, "posible detención"
    wide = mode == "abierta"
    if mode != "veto" and eligible(m, p):
        if mode not in ("cifras", "prudente") and allow_long(m, e, wide):
            return {"t": None, "side": 1, "at": m["start"] + 9.9}, "prolongado"
        if (
            not value
            and allow_short(m, e, wide)
            and (mode != "prudente" or e["strong"] > 5.5)
        ):
            return {
                "t": 0.8 * e["clock"] + 0.2 * m["clock"],
                "side": -1,
                "at": m["start"] + 9.9,
            }, "nueva cifra"
    if value:
        return value, "corrección" if value != initial else "conservada"
    if not m["eligible"]:
        return None, "seguimiento o señal"
    if not eligible(m, p):
        return None, "detalle"
    if e["upper"] > 0.1:
        return None, "cruce sin confirmar"
    if e["strong"] < 2:
        return None, "avance incierto"
    return None, "duración incierta"


def predict(old, m, p, simple, pares):
    e = evidence(m, p, simple, pares)
    out = old.copy()
    for mode in MODES[4:]:
        out[mode], why = choose(m, p, old["estricta"], e, mode)
    return out, e, why
