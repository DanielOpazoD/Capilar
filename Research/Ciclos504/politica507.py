"""Revisar abstenciones de 496 usando únicamente observaciones de una toma."""

from statistics import median
from math import isfinite
import freno506, memoria504


def num(x):
    return type(x) in (float, int) and isfinite(x)


def trial(r, *, memory=True, seq=True, brake=True):
    """Índice auxiliar para cierre intermitente, con veto físico previo."""
    z, m, n, s, d = r["residual"], r["memory"], r["neural"], r["seq"], r["risk"]
    if not r["valid"] or not r["tracked"] or r["496"] or not r["visible"]["complete"]:
        return None
    if not (
        num(z.get("estimate"))
        and 7.75 <= z["estimate"] <= 9.5
        and num(z.get("rate"))
        and num(z.get("event"))
        and n["point"] >= 8
        and r["opt"] <= 0.45
    ):
        return None
    if brake and (
        max(n["pointSD"], n["beforeSD"]) > 0.20
        or freno506.conflict(z["rate"], z["estimate"])
    ):
        return None
    values = [d["event"], n["event"], z["event"]]
    if memory:
        if not (
            num(m.get("time"))
            and m["time"] >= 8
            and m["stability"] >= 0.4
            and m["rebound"] <= 0.025
            and m["views"] == 2
        ):
            return None
        values.extend([m["event"], m["persistence"], 0.5 + 0.5 * m["late"]])
    if seq:
        values.extend([s["sustain"], s["arrived"], 0.5 + 0.5 * s["support"]])
    return min(values)


def early(r, seq=True, memory=True):
    s, n, m = r["seq"], r["neural"], r["memory"]
    a = r["stability"].get("crossing")
    if not num(a) or not 0.5 < a <= 6 or r["opt"] > 0.45:
        return None
    if not num(r["local"].get("end")) or abs(r["local"]["end"]) > 0.055:
        return None
    if not (
        r["risk"]["event"] >= 0.6
        and n["event"] >= 0.65
        and n["late"] <= 0.15
        and n["point"] < 6.75
        and abs(n["point"] - a) < 1.65
    ):
        return None
    if seq and (
        min(s["sustain"], s["arrived"]) < 0.75
        or s["point"] > 6.9
        or s["support"] > 0.20
    ):
        return None
    if memory and (
        not num(m["event"])
        or m["event"] < 0.75
        or m["late"] > 0.25
        or m["rebound"] > 0.035
    ):
        return None
    # Doble peso de la estimación regional. Se acota el desplazamiento para
    # evitar que la duración típica del banco sustituya el cruce observado.
    times = [a, a, n["point"]]
    if seq:
        times.append(s["point"])
    if num(r["tissue"].get("time")) and abs(r["tissue"]["time"] - a) <= 0.5:
        times.append(r["tissue"]["time"])
    t = median(times)
    return a + max(-0.3, min(0.3, t - a))


def classify(
    r, threshold, *, memory=True, seq=True, brake=True, extra=True, short=True
):
    if r["496"]:
        return r["496"], "se conserva 496"
    if not r["valid"] or not r["tracked"]:
        return None, "sin seguimiento"
    z, m, n, s, d = r["residual"], r["memory"], r["neural"], r["seq"], r["risk"]
    if not r["visible"]["complete"]:
        return None, "celdas ópticas ausentes"
    at = r["origin"] + 9.9
    if short:
        t = early(r, seq, memory)
        if t is not None:
            return dict(side=-1, t=t, at=at), "cierre regional temprano"
    review = r["brake"] if brake else freno506._review(r, dispersion=None, margin=None)
    vote = not review["veto"]
    if vote:
        if memory and (
            not num(m["time"])
            or m["time"] < 8
            or m["event"] < 0.75
            or m["late"] < 0.5
            or m["stability"] < 0.4
        ):
            return None, "memoria óptica insuficiente"
        if seq and (min(s["sustain"], s["arrived"]) < 0.75 or s["point"] < 7.4):
            return None, "llegada sin continuidad neuronal"
        return dict(side=1, t=None, at=at), "déficit y cierre posterior"
    score = trial(r, memory=memory, seq=seq, brake=brake) if extra else None
    if score is not None and score > threshold:
        return dict(side=1, t=None, at=at), "evidencia intermitente corroborada"
    return None, review["reason"]


OMIT = dict(
    sinMemoria="memory",
    sinSecuencia="seq",
    sinFreno="brake",
    sinRescateExtra="extra",
    sinCifra="short",
)


def decide(r, diagnostics=False, threshold=None):
    if threshold is None:
        from desarrollo507 import limit

        threshold = limit()
    r["memory"] = memoria504.predict(r)
    r["brake"] = freno506.predict(r)
    r["index"] = trial(r)
    r["508"], r["reason508"] = classify(r, threshold)
    if diagnostics:
        for name, flag in OMIT.items():
            r[name] = classify(r, threshold, **{flag: False})[0]
    return r
