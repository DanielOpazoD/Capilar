"""Una sola política para todas las tomas. Sin identidad de banco, guante o cámara."""

from fusion123 import inputs, probabilities, sigmoid
from r115.calidad import quality as clipping
import numpy as np


def count(e):
    return np.array([v is not None for v in e])


def advise(p, u, z):
    t = z["when"]
    vote = np.column_stack(
        [p[f"n{j}_curve"][:, -1] for j in (110, 111, 116)] + [u["vote"].mean(1)]
    )
    conf = vote.mean(1)
    mass = u["mass"].mean(1)
    _, _, _, alert, severe = clipping(p["sat"])
    stability = np.std(
        np.column_stack(
            [u["expected"].mean(1), u["direct"].mean(1), p["n111_peak"], p["n110_late"]]
        ),
        axis=1,
    )
    noisy = u["scale"][:, -4:].mean((1, 2))
    # La precisión temporal y la existencia de cruce son variables distintas.
    rank = z["cross"] + 0.40 * z["quality"] - 1.3 * stability - 0.5 * alert
    supported = (
        (conf > 0.74)
        & (mass > 0.57)
        & ~severe
        & (p["n110_quality"] > -0.95)
        & (t > 0.8)
        & (t < 9.60)
        & (stability < 0.80)
    )
    tier = np.digitize(t, [4.0, 5.8, 7.7])
    return dict(
        rank=rank,
        credible=supported,
        tier=tier,
        consensus=conf,
        mass=mass,
        noise=noisy,
        spread=stability,
    )


def decide(origin, anchor, prev, start, z, g, policy):
    old = count(prev)
    agree = count(origin) & count(anchor)
    weak = g["consensus"] < policy["support"]
    # Revisión de admisiones discordantes y de casos en que todos los modelos discrepan de la señal.
    veto = old & ((~agree & weak) | (g["consensus"] < policy["floor"]))
    opening = (~old) & g["credible"] & (g["rank"] > np.array(policy["cuts"])[g["tier"]])
    when = z["when"]
    dates = []
    reasons = []
    for j, p in enumerate(prev):
        a = float(start[j])
        if veto[j]:
            event = None
            reason = "cruce sin corroborar"
        elif p:
            base = float(p["t90"])
            delta = when[j] + a - p["onset"] - base
            blend = policy["lateBlend"] if base >= 5.5 else policy["blend"]
            delta = (
                0.0 if abs(delta) > 1.5 else float(np.clip(blend * delta, -0.38, 0.38))
            )
            event = dict(onset=p["onset"], at=max(p["at"], a + 9.9), t90=base + delta)
            reason = "fecha conservada" if delta == 0 else "fecha revisada"
        elif opening[j]:
            event = dict(onset=a, at=a + 9.9, t90=float(when[j]))
            reason = "cruce adicional"
        else:
            event = None
            reason = (
                "incertidumbre temporal" if g["credible"][j] else "señal insuficiente"
            )
        dates.append(event)
        reasons.append(reason)
    return dates, reasons


def predict_stage(origin, anchor, prev, start, p, u, policy):
    z = probabilities(policy["models"], *inputs(p, u, policy["mode"]))
    g = advise(p, u, z)
    events, why = decide(origin, anchor, prev, start, z, g, policy)
    return events, why, z, g
