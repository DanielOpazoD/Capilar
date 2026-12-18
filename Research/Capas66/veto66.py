"""El módulo añadido decide conservar o suprimir una emisión congelada. No puede proponer tiempos."""

import numpy as np


def intercept(event, evidence, policy):
    if event is None or policy["feature"] == "ninguna":
        return event
    r = evidence[policy["feature"]]
    if not np.isfinite(r):
        raise ValueError("Falta evidencia de la decisión")
    if r > policy["above"]:
        return None
    return event


def optical(m, ts, event):
    """Predictores de contaminación. Solo superficies visibles, sin información de la curva real."""
    t = ts - event["onset"]
    assert np.all(ts <= event["at"] + 1.0e-6)
    crossing = t - event["t90"]
    core = m[:, 4] ** 2
    mass = core.sum((-1, -2))

    def avg(v):
        return (core * v).sum((-1, -2)) / np.maximum(mass, 1.0e-5)

    late = (crossing >= -0.5) & (crossing <= 0.5)
    initial = (t >= -0.6) & (t <= 0.45)
    shadow = (m[:, 2] ** 2).sum((-2, -1)) / np.maximum(m[:, 2].sum((-2, -1)), 1.0e-4)
    light = avg(m[:, 3])
    edge = avg(m[:, 1] + m[:, 2])

    def peak(v, idx):
        return float(np.max(v[idx], initial=0.0))

    return dict(
        sombra=peak(shadow, initial),
        destello=peak(light, late),
        borde=peak(edge, late),
        interferencia=peak(np.maximum(edge, light), late),
    )


def evidence(m, q, ts, event):
    # Imágenes muestreadas de la película únicamente hasta la emisión original.
    stop = int(np.searchsorted(ts, event["at"] + 1.0e-7, side="right"))
    m, q, ts = m[:stop], q[:stop], ts[:stop]
    if not len(ts):
        raise ValueError("La decisión es anterior al primer fotograma")
    r = optical(m, ts, event)
    t = ts - event["onset"]
    f = m[:, 4]
    support = f * m[:, 0] * (1.0 - m[:, 1]) * (1.0 - m[:, 3])
    strength = (support * f).sum((-2, -1))

    def projected(k):
        # En estos canales la señal estimada ya incorpora una potencia del perfil.
        return ((support * m[:, k]).sum((-2, -1)) / np.maximum(1.0e-6, strength)).clip(0.0, 1.0)

    d = projected(5)
    v = projected(6)
    late = t >= event["t90"] + 0.25
    after = t >= 0.35

    def tail(z):
        return float(np.median(z[-4:]))

    def level(z, mask):
        return float(np.median(z[mask])) if mask.any() else tail(z)

    active = float(np.max(v[after], initial=0.0))
    start = float(np.max(d[after], initial=0.0))
    confidence = tail(q[:, 1])
    r.update(
        pendiente=tail(v),
        remanente=tail(d),
        curva=tail(q[:, 0]),
        duda=1.0 - confidence,
        posterior=level(d, late),
        sinCambio=1.0 - active,
        sinHuella=1.0 - start,
        concordancia=(tail(q[:, 0]) + tail(d) + 1.0 - confidence) / 3.0,
    )
    return r
