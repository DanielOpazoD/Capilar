"""Contrastar una propuesta ≥8 s con el conjunto de relojes globales.

El veto es un freno para AVISOS NUEVOS. Nunca invalida una decisión anterior.
Las correcciones de cifras de 496 solo se registran en modo diagnóstico.
"""

from math import isfinite

from revision513 import predict as review513

INPUTS = ("valid", "tracked", "clock", "boundary", "dual", "risk", "local", "496")
CLOCKS = ("clock", "boundary", "dual")


def _time(r, k, name):
    x = r.get(k)
    t = x.get(name) if isinstance(x, dict) else None
    if type(t) in (int, float) and 0 <= t < 1e100 and isfinite(t):
        return t


def predict(r):
    """Una sola toma. La referencia, la familia y los metadatos quedan fuera."""
    evidence = {"candidate": False, "revision513": False}

    def result(reason, veto=True):
        return {"veto": veto, "upgrade": False, "reason": reason, "evidence": evidence}

    if not isinstance(r, dict) or r.get("valid") != 1 or r.get("tracked") != 1:
        return result("falta seguimiento del tejido")
    points = [_time(r, k, "point") for k in CLOCKS]
    if None in points:
        return result("faltan relojes globales")

    # Tratar los tres predictores correlacionados como una sola familia.
    low, mid, high = sorted(points)
    crossing = _time(r, "local", "crossing")
    forecast = _time(r, "local", "forecast")
    late = all(x is not None and x >= 8 for x in (crossing, forecast))
    old = review513(r)["upgrade"]
    evidence.update(
        earliest=low,
        median=mid,
        latest=high,
        spread=high - low,
        lateClocks=sum(t >= 8 for t in points),
        localLate=late,
        gap=None if crossing is None else crossing - mid,
        revision513=old,
        candidate=old and mid >= 8,
    )
    if high < 8:
        if late:
            return result(
                "cruce y proyección locales tardíos con los tres relojes globales antes de 8 s"
            )
        return result("los tres relojes globales sitúan el cruce antes de 8 s")
    if old:
        return result(
            "se conserva la cifra de 496 por falta de replicación de la corrección",
            False,
        )
    return result("sin veto global, se requiere corroboración del tejido", False)
