"""Revisar únicamente los avisos de prolongación que abriría una abstención de 496.

Recibe una fila con señales individuales calculadas hasta el instante de lectura.
La dispersión de los dos relojes neuronales y el contraste exponencial pueden
vetar un aviso. Nunca se adelanta el T90 con la extrapolación.
"""

from math import isfinite, log

INPUTS = ("496", "valid", "tracked", "risk", "neural", "residual", "local", "stability")


def _num(v):
    return type(v) in (int, float) and isfinite(v)


def _unit(*values):
    return all(_num(v) and 0 <= v <= 1 for v in values)


def conflict(rate, estimate, margin=0.50):
    """D(t)=exp(-k t) alcanzaría D=0,1 antes de ocho y lejos del reloj local."""
    return min(8.0, estimate - margin) * rate > log(10.0)


def _review(r, *, arrival=0.80, dispersion=0.20, margin=0.50):
    def reject(reason):
        return {"veto": True, "score": 0.0, "reason": reason}

    if not isinstance(r, dict) or "496" not in r:
        return reject("falta la lectura inicial")
    if r["496"] is not None:
        return dict(veto=False, score=0.0, reason="se conserva 496")
    if r.get("valid") != 1 or r.get("tracked") != 1:
        return reject("sin seguimiento del tejido")
    d, n, z = (r.get(k) for k in ("risk", "neural", "residual"))
    if not all(isinstance(v, dict) for v in (d, n, z)):
        return reject("faltan señales de recuperación")
    if (
        not _unit(d.get("event"), n.get("event"), n.get("errorEvent"), z.get("event"))
        or min(d["event"], n["event"]) < arrival
        or n["errorEvent"] < 0.75
        or z["event"] < 0.80
    ):
        return reject("llegada sin corroborar")
    if (
        not _unit(z.get("late"), n.get("late"))
        or not _num(n.get("point"))
        or not 8 <= n["point"] <= 9.9
    ):
        return reject("la red no corrobora el lado tardío")
    # Mantener la corroboración óptica de las aperturas de 502.
    if z.get("side") != 1:
        a, b = r.get("local"), r.get("stability")
        observed = a.get("observed8") if isinstance(a, dict) else None
        crossing = b.get("crossing") if isinstance(b, dict) else None
        if not (
            z.get("side") is None
            and z.get("reason") == "frontera ambigua"
            and z["late"] >= 0.40
            and _num(observed)
            and observed >= 0.095
            and _num(crossing)
            and crossing >= 8
            and n["late"] >= 0.50
        ):
            return reject("déficit tardío sin corroborar")
    sd = n.get("beforeSD"), n.get("pointSD")
    if not all(_num(v) and v >= 0 for v in sd) or (
        dispersion is not None and max(sd) > dispersion
    ):
        return reject("relojes neuronales dispersos")
    k, t = z.get("rate"), z.get("estimate")
    if not (_num(k) and k > 0 and _num(t) and 6.5 <= t <= 9.5):
        return reject("cinética incompleta")
    if margin is not None and conflict(k, t, margin):
        return reject("la velocidad permite un cruce más temprano")
    # Solo ordena avisos que hayan superado los vetos. No es una probabilidad.
    return dict(
        veto=False,
        score=0.5 * (z["late"] + n["late"]),
        reason="prolongación corroborada",
    )


def predict(r):
    """Una fila por película. Conservar primero la decisión ya existente de 496."""
    return _review(r)


if __name__ == "__main__":
    from argparse import ArgumentParser
    import json
    import sys

    parser = ArgumentParser(
        description="Revisar una fila JSON con las señales de una película."
    )
    parser.add_argument(
        "archivo", help="Fila JSON de entrada, o - para la entrada estándar"
    )
    name = parser.parse_args().archivo
    if name == "-":
        row = json.load(sys.stdin)
    else:
        with open(name, encoding="utf-8") as fh:
            row = json.load(fh)
    print(json.dumps(predict(row), ensure_ascii=False, allow_nan=False))
