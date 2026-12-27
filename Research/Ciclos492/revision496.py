"""Contraste secundario. Confirmar el cruce por la amplitud que queda después de él."""

from statistics import median


def rescue(r):
    # No sustituir una lectura ya emitida, ni volver a abrir una lectura vetada.
    if r["496"] or r["489T"] or not r["valid"] or not r["tracked"]:
        return r["496"], r["reason"]
    if r["opt"] is None or r["opt"] >= 0.45:
        return None, "compresión incierta"
    z, w, d, n, l = r["tissue"], r["windows"], r["risk"], r["dual"], r["local"]
    if (
        w["veto"]
        or z["veto"]
        or z["crossing"] is None
        or z["uncertainty"] is None
        or z["span"] is None
        or z["deficit"] is None
        or z["raw8"] is None
    ):
        return None, "sin corroboración espacial"
    at = r["origin"] + 9.9
    # Si el color ya ha vuelto, la red de evento puede estar penalizando la ausencia
    # de una pendiente tardía. Dos referencias deben seguir viendo el mismo cruce.
    if (
        z["time"]
        and z["time"] <= 6.5
        and z["side8"] == -1
        and z["deficit"] + z["uncertainty"] <= 0.08
        and z["raw8"] < 0.08
        and z["span"] < 0.5
        and z["agreement"] >= 0.75
        and l.get("time")
        and abs(l["time"] - z["time"]) <= 0.5
    ):
        clocks = [z["time"], l["time"]]
        if abs(n["point"] - z["time"]) <= 0.75:
            clocks.append(n["point"])
        return dict(
            side=-1, t=median(clocks), at=at
        ), "color restituido con dos referencias"
    # Si aún quedaba déficit a los ocho segundos, exigir un descenso local posterior,
    # un cruce persistente de la referencia y apoyo de los otros relojes.
    late = (
        z["crossing"] >= 8.5
        and z["span"] <= 0.55
        and z["uncertainty"] <= 0.025
        and z["raw8"] - z["uncertainty"] > 0.1
        and z["deficit"] < 0.1
        and (z["drop"] or 0) > 0.015
        and z["agreement"] >= 0.55
        and w["time"]
        and w["time"] >= 8
        and (l.get("time") or 0) >= 8
        and d["event"] >= 0.85
        and n["last"][0] >= 0.80
        and n["point"] >= 7.75
    )
    if late:
        return dict(side=1, t=None, at=at), "déficit a ocho y cruce local posterior"
    return None, "sin aclarar el final"
