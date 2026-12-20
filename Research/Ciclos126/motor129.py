"""Primero admitir con evidencia y dos votos binarios. Sólo entonces fechar."""

import numpy as np
from puerta127 import observe, score
from r117.riesgo import fit, predict
from r115.calidad import quality
from evidencia108 import sigmoid


def yes(items):
    return np.array([a is not None for a in items])


def features(p, u, w):
    votes = [p[f"n{j}_curve"][:, -1] for j in (110, 111, 116)] + [u["vote"].mean(1)]
    if w is not None:
        votes.extend([w["vote"].mean(1), sigmoid(w["exists"]).mean(1)])
    votes = np.column_stack(votes)
    _, _, _, alert, clipped = quality(p["sat"])
    return dict(
        consensus=votes.mean(1),
        disagreement=votes.std(1),
        minimum=votes.min(1),
        quality=p["n110_quality"],
        alert=alert,
        clipped=clipped,
    )


def margin(a, b, f, s):
    # El acuerdo anterior reduce el nivel de evidencia adicional requerido.
    # El nivel es constante para toda duración. El desacuerdo exige corroboración.
    v = f["consensus"]
    q = f["quality"]
    pure = s - 2 * f["disagreement"] - 0.35 * f["alert"] + np.clip(0.45 * q, -1.3, 0.20)
    return np.where(
        a & b,
        np.minimum(5 * (v - 0.46), s + 1.0),
        np.where(
            a | b,
            np.minimum(7 * (v - 0.88), s - 0.70),
            np.where(f["clipped"] | (q < -0.95), -10.0, pure),
        ),
    )


def choose(a, b, f, s, cut):
    raw = margin(a, b, f, s)
    distance = raw - np.where(a | b, 0.0, cut)
    return dict(**f, score=s, margin=distance, admitted=distance > 0)


def clock_inputs(p, u, w):
    dates = [
        p["v"][:, 1],
        p["n110_late"],
        p["n111_peak"],
        p["n116_late"],
        u["direct"].mean(1),
        u["expected"].mean(1),
    ]
    extra = [u["spread"], u["width"], u["mass"].mean(1), u["logit"], p["n110_quality"]]
    more = [p["v"][:, :4], u["direct"], u["expected"], u["peak"]]
    if w is not None:
        for key in ["direct", "condition", "local", "refined"]:
            dates.append(w[key].mean(1))
            more.append(w[key])
        more.append(w["modal"])
        extra.extend(
            [
                w["dateStd"],
                w["width"],
                w["peakMass"],
                w["logit"],
                w["kinetics"][:, -4:].mean(1),
            ]
        )
    seed = np.median(np.column_stack(dates), axis=1)
    delta = (np.column_stack(dates + more) - seed[:, None]).clip(-2.0, 2.0)
    # Dos ajustes Huber. La contribución local es continua, jamás cambia la admisión.
    proximity = np.exp(-0.5 * ((seed - 7.0) / 1.3) ** 2)
    x = np.column_stack(
        [seed, delta, abs(delta), delta * np.tanh((seed[:, None] - 5) / 2), *extra]
    )
    return seed, x, proximity


def clocks(seed, x, t, ok):
    model = fit(x[ok], (t - seed)[ok], False)
    # Más peso en 6–8 s sin truncar las colas ni usar la etiqueta en inferencia.
    repeats = 1 + np.rint(4 * np.exp(-0.5 * ((t - 7) / 1.25) ** 2)).astype(int)
    ix = np.repeat(np.flatnonzero(ok), repeats[ok])
    return [model, fit(x[ix], (t - seed)[ix], False)]


def date(seed, x, near, models):
    broad, focus = [np.mean([predict(x, m[j]) for m in models], axis=0) for j in (0, 1)]
    return dict(
        seed=seed,
        broad=seed + broad,
        focus=seed + focus,
        smooth=seed + broad + (focus - broad) * near,
    )


def emit(start, admitted, when):
    assert np.isfinite(when).all() and len(start) == len(admitted) == len(when)
    return [
        dict(onset=float(t), at=float(t) + 9.9, t90=float(np.clip(z, 0.5, 9.75)))
        if ok
        else None
        for t, ok, z in zip(start, admitted, when)
    ]


def blend(z, anchor):
    for key in ["broad", "smooth"]:
        v = z[key]
        old = np.array([a["t90"] if a is not None else t for a, t in zip(anchor, v)])
        z["mix" + key] = old + 0.60 * (v - old).clip(-0.92, 0.92)
    return z


def run(origin, anchor, start, p, u, w, policy):
    a, b = yes(origin), yes(anchor)
    s = score(observe(p, u, w), policy["models"])
    from soporte129 import second

    f = features(p, u, w)
    support = second(observe(p, u, w), f, policy["support"])
    s = (
        s
        + policy["weight"] * support
        + policy["reliability"] * np.clip(f["quality"], -1.0, 1.0)
    )
    g = choose(a, b, f, s, policy["cut"])
    z = blend(date(*clock_inputs(p, u, w), policy["clocks"]), anchor)
    events = emit(start, g["admitted"], z[policy["clock"]])
    why = np.where(
        g["admitted"],
        np.where(a | b, "cruce corroborado", "cruce adicional"),
        np.where(a | b, "cruce sin corroborar", "evidencia insuficiente"),
    )
    return events, why, z, g
