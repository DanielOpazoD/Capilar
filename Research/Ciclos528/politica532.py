"""Combinaciones candidatas. La evidencia parcial jamás emite segundos ni alarmas."""

from inferir531 import predict
from cierre532 import describe
from perfil532 import score
from reposo532 import check


def choice(d, s, w):
    if not d:
        return {
            "signal": False,
            "primary": None,
            "backup": None,
            "curve": None,
            "reason": "Ventana insuficiente",
        }
    # Comprobar independencia respecto de la falange y movimiento del operador.
    signal = bool(
        d["track"] >= 0.45
        and d["strength"] >= 5
        and d["drop"] >= 0.045
        and d["agree"] >= 0.77
        and d["refjump"] < 0.021
        and d["drift"] < 0.11
        and d["flicker"] < 0.08
        and d["event"] >= 0.965
        and d["bic"] > 6
    )
    curve = (
        d["tau"]
        if d["drop"] > 0.025 and d["upper"] <= d["left"] and d["bic"] >= 8
        else None
    )
    common = (
        signal
        and curve is not None
        and d["diff"] <= 0.20
        and d["stable"] < 0.13
        and d["sd"] < 0.12
        and d["truthfree"] < 0.58
        and d["sat"] < 0.08
        and d["time"] <= d["left"] - 0.15
        and d["hit"] > 0.31
        and d["level"] > 0.89
        and d["track"] >= 0.65
    )
    # Una estimación común. La señal de reposo solo puede corroborarla o vetarla.
    t = 0.7 * d["time"] + 0.3 * d["tau"]
    primary = (
        t
        if common
        and d["truthfree"] < 0.5
        and s >= 0.52
        and d["ratio"] > 1.1
        and abs(d["tail"]) < 0.035
        and d["agree"] >= 0.88
        else None
    )
    backup = (
        t
        if common
        and w
        and w["back"] >= 0.77
        and abs(w["residual"]) + 0.50 * w["dispersion"] < 0.10 * d["drop"]
        and w["spread"] < 0.007
        and s > 0.37
        and d["ratio"] > 0.72
        else None
    )
    return dict(
        signal=signal,
        primary=primary,
        backup=backup,
        curve=curve,
        reason="Candidato"
        if primary
        else (
            "Cambio visible sin cierre inequívoco" if signal else "Señal insuficiente"
        ),
    )


def run(x, info, rest=None):
    p = predict(x)
    scores = score(x)
    rows = []
    for i, (a, m, v, s) in enumerate(zip(x, info, p, scores)):
        d = describe(a, m, v)
        w = None if rest is None else check(rest[i])
        answers = choice(d, s, w)
        if d:
            end = v[:, d["n"] - 1]
            for j, name in enumerate(["raw", "ratio", "clean", "paired"]):
                answers[name] = (
                    end[j, 2] if end[j, 1] >= 0.4 and end[j, 0] >= 0.9 else None
                )
            answers["ensemble"] = (
                d["time"] if d["hit"] >= 0.4 and d["event"] >= 0.9 else None
            )
        rows.append(dict(**answers, forest=s, features=d, rest=w))
    return rows
