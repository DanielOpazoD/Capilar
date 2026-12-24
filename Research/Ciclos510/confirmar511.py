"""Revisar la evidencia de llegada por separado del reloj guardado."""

from math import isfinite
from freno506 import conflict


def number(a):
    return type(a) in (int, float) and isfinite(a)


def review(r, *, partial=True, kinetic=True, network=True, holdout=True):
    m, n, d, s = r["first"], r["neural"], r["dual"], r["seq"]
    v = r["visible"]
    z = r["residual"]
    t = m.get("time")

    def reject(reason):
        return dict(side=None, t=None, reason=reason)

    if not (r["valid"] and r["tracked"]):
        return reject("sin seguimiento")
    if not v["supported" if partial else "complete"]:
        return reject("tejido persistente insuficiente")
    if not number(t):
        return reject("falta reloj temprano")
    if holdout and not m["confirmed"]:
        return reject(m["reason"])
    if network and min(s["sustain"], s["arrived"]) < 0.50:
        return reject("llegada sin respaldo secuencial")
    arrival = min(d["event"], r["risk"]["event"])
    if t >= 8:
        # Una hipótesis óptica de lado impreciso requiere dos relojes neuronales
        # concordantes y confirmación fuerte. Mantener el veto cinético en ambas vías.
        optical = arrival >= 0.80 and m["late"] >= 0.80
        paired = (
            network
            and r["risk"]["event"] >= 0.80
            and min(s["sustain"], s["arrived"]) >= 0.85
            and s["late"] >= 0.65
            and n.get("point", 0) >= 8
        )
        if not (optical or paired) or t > 9.5:
            return reject("lado tardío sin suficiente respaldo")
        if not number(m.get("noise")) or m["noise"] > 0.015:
            return reject("incertidumbre óptica alta")
        if kinetic:
            if (
                not all(number(z.get(k)) for k in ("rate", "estimate"))
                or z["rate"] <= 0
            ):
                return reject("cinética sin estimar")
            if conflict(z["rate"], z["estimate"]):
                return reject("la velocidad permite un cruce más temprano")
            if max(n["pointSD"], n["beforeSD"]) > 0.2:
                return reject("dispersión de los relojes")
        return dict(
            side=1,
            t=None,
            reason="déficit y cierre confirmado"
            if optical
            else "dos relojes y cierre confirmado",
        )
    if t <= 6.5 and m["late"] <= 0.10 and arrival >= 0.60 and n["event"] >= 0.65:
        a = r["stability"].get("crossing")
        if not number(a) or not 0.5 < a < 7 or abs(a - t) > 0.75 or m["event"] < 0.90:
            return reject("cruce temprano no reproducible")
        if network and (s["late"] > 0.2 or s["point"] >= 7.25 or s["sustain"] < 0.75):
            return reject("el reloj temprano discrepa")
        if not number(r["local"].get("end")) or abs(r["local"]["end"]) > 0.055:
            return reject("color final inestable")
        return dict(side=-1, t=t, reason="cierre temprano confirmado")
    return reject("frontera temporal incierta")
