"""Políticas experimentales. El reloj no recibe las demás películas de la mano."""

from lector358r import revision
from politica357 import config, decide

from experto361 import predict


def veto(m, p):
    # Si el verde y el azul descienden, el mero descenso del contraste no prueba cruce.
    return m["optical"] < -1 and m["signal"] < 0 and p["finish"] < 0


def combine(old, m, p):
    # Ante una corrección incompatible de lado, conservar el tiempo protegido.
    mix = old["mezcla"]
    if not mix or not m["valid"] or mix["side"] == 0:
        return mix
    if not (m["optical"] < -1.0 or (mix["t"] < 4 and min(m["t"], m["clock"]) > 5.5)):
        return mix
    if m["clock"] < 3 and mix["t"] < 3:
        return mix
    t = 0.5 * m["clock"] + 0.5 * p["corrected"]
    if (t >= 8) != (mix["side"] == 1):
        return mix
    return dict(mix, t=t)


def long_gate(m, p, hard=True):
    # Tiempo interno y categoría se mantienen separados.
    if not (
        m["eligible"]
        and min(m["t"], m["clock"]) >= 8
        and p["long"] > 0.6
        and p["finish"] > 1
        and m["rank"] >= 0.90
        and m["coherence"] >= 0.65
        and m["worstDrop"] > 0.025
    ):
        return False
    return m["crossMargin"] >= 0 if hard else m["d8"] >= 0.095 and m["end"] <= 0.105


def short_gate(m, p, strict=False):
    if not (m["eligible"] and m["snr"] >= 5 and m["span"] < 1 and m["diff"] < 0.8):
        return False
    if max(m["t"], p["corrected"], m["clock"]) >= 7.4 or p["long"] >= -1.8:
        return False
    if m["optical"] < -1 or p["finish"] < 1.5 or m["signal"] < 0:
        return False
    if (strict or m["clock"] < 5) and (
        m["signal"] < 0.45 or m["high"] >= 7.4 or m["diff"] >= 0.6
    ):
        return False
    if m["clock"] >= 5:
        return m["rank"] >= 0.7 and m["coherence"] >= 0.55 and m["speed"] > 0
    return True


def choose(old, m, p, mode):
    base = old["base"]
    blend = combine(old, m, p)
    if not m["valid"] or mode == "tiempo":
        return blend, "previa" if base else "registro"
    if base:
        if mode != "sinFreno" and veto(m, p):
            return None, "detención posible"
        return blend, "corrección" if blend != old["mezcla"] else "previa"
    if mode == "freno":
        return None, "sin apertura"
    if not m["eligible"]:
        return None, "registro"
    if mode != "sinCalidad" and (p["loss"] or p["codec"] is None):
        return None, "detalle insuficiente"
    at = m["start"] + 9.9
    if mode != "sinCategoria" and long_gate(m, p, mode != "amplia"):
        return {"t": None, "side": 1, "at": at}, "categoría"
    if short_gate(m, p, mode == "estricta"):
        t = 0.5 * m["clock"] + 0.5 * p["corrected"]
        return {"t": t, "side": -1, "at": at}, "nueva cifra"
    if max(m["clock"], m["t"], p["corrected"]) >= 7.4 or p["long"] >= -1.8:
        return None, "frontera o cola"
    if m["diff"] >= 0.8 or m["span"] >= 1:
        return None, "relojes"
    return None, "evidencia insuficiente"


MODES = (
    "base",
    "mezcla",
    "revision",
    "tiempo",
    "freno",
    "sinFreno",
    "sinCalidad",
    "sinCategoria",
    "estricta",
    "amplia",
    "principal",
)


def policies(base, m, v, model, settings=None):
    old, _ = decide(base, m, config() if settings is None else settings)
    old["revision"] = revision(old, m)
    p = predict(m, v, model)
    results = {k: old[k] for k in MODES[:3]}
    for mode in MODES[3:]:
        results[mode], reason = choose(old, m, p, mode)
    return results, p, reason
