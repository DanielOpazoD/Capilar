"""Selección por evidencia disponible. Sin identificación de la mano ni acceso al simulador."""

import numpy as np


def describe(a):
    (
        clock,
        noise,
        curve,
        stop,
        base,
        amp,
        drop,
        agree,
        flow,
        skin,
        err,
        ref,
        rough,
        shift,
    ) = a[:14]
    trees = a[66]
    heads = a[67:83].reshape(4, 4)
    event, hit, t, level = heads.mean(0)
    before = a[83:99].reshape(4, 4).mean(0)
    end, q, start = a[-3:]
    ready = end >= 0.88 and start >= 0.55 and q >= 4.0
    signal = (
        ready
        and drop > 0.035
        and agree >= 0.60
        and flow > 0.4
        and skin > 0.72
        and err < 0.16
        and event > 0.88
        and curve > 0.10
    )
    steady = (
        signal
        and t < end - 0.22
        and abs(t - before[2]) < 0.19
        and heads[:, 2].std() < 0.31
        and abs(t - clock) < 0.63
        and shift < 0.34
        and level > 0.906
        and hit > before[1] - 0.14
        and stop > -0.75
    )
    score = 0.58 * trees + 0.26 * hit + 0.09 * before[1] + 0.07 * flow
    # El ajuste puede sesgarse hacia tiempos cortos con respuesta lenta. Acotar su influencia.
    time = t + 0.16 * np.clip(clock - t, -0.27, 0.35)
    reason = (
        "corta"
        if not ready
        else "señal"
        if not signal
        else "estabilidad"
        if not steady
        else "cierre"
    )
    bucket = int(end > 2.4) + int(end > 3.7)
    return bool(steady), float(score), float(time), reason, bucket


def decide(a, cuts):
    ok, s, t, reason, b = describe(a)
    out = {
        "538": t if ok and s > cuts[b] else None,
        "sensible": t if ok and s > cuts[b] - 0.065 else None,
        "score": s,
        "reason": reason,
    }
    nets = a[67:83].reshape(4, 4)
    for k, v in zip(
        ["local", "relativa", "localAux", "relativaAux", "red"], [*nets, nets.mean(0)]
    ):
        out[k] = float(v[2]) if v[1] > 0.55 and v[0] > 0.90 and v[2] < a[-3] else None
    out["exponencial"] = (
        float(a[0]) if a[2] > 0.3 and a[6] > 0.05 and a[0] < a[-3] - 0.1 else None
    )
    return out
