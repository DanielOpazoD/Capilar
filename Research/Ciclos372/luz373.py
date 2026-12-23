"""Evidencia temporal de cruce bajo una misma corrección de luz por video.

infer(inputs) admite las tres vistas de red367.input_data, como compare_arms de
368. Devuelve un vector por atributo. Cada fila usa exclusivamente ese video.
Se supone una corrección escalar entre −0,65 y +0,65 que modula la rampa de
luz355.adjusted a lo largo de toda la grabación. La interpolación lineal entre
las tres predicciones es una aproximación local. Ni el ancho compatible ni
su versión suavizada representan probabilidades calibradas.

El déficit, las caídas y los márgenes son fracciones. Se compara 8 s con
la media de 9,50 y 9,75 s. La caída es positiva durante la recuperación.
La mezcla estándar emplea 60 % de la red individual y 40 % de la pareada.

- drop, margin y early_drop miden el cambio tardío, la distancia mínima al
  umbral desde ambos lados y el cambio previo (6–8 s) en la mezcla estándar.
- drop_min y gap_drop son la peor caída entre las seis curvas y el máximo
  desacuerdo entre redes a igual corrección de luz.
- joint, joint_soft y margin_best miden la fracción de luz compatible con
  cruce en ambas redes, su versión suavizada y el mejor margen simultáneo.
- drift8, drift_end y drift_drop son diferencias centradas por unidad de
  corrección. ref_drift y shaft_drift miden el cambio final menos inicial
  en la referencia externa y la falange, en las unidades de red367.
- agreement es el cambio neto de 8 a 9,75 s dividido por la variación
  total más 0,005. reversal acumula las subidas del déficit en ese lapso.
- clock promedia en segundos los relojes de las dos redes con luz central.
  clock_sd recoge la desviación estándar de los seis relojes en segundos.
"""

from itertools import combinations

import numpy as np

LIGHTS = ("minus", "std", "plus")
ARMS = ("simple", "pares")


def _support(margins):
    """Márgenes de forma (3 luces, 4 desigualdades, N videos).

    Para cada mitad de la banda de luz, halla la intersección de los intervalos
    con los cuatro márgenes positivos. La envolvente mínima de las cuatro rectas
    alcanza el máximo en un extremo o en una intersección entre rectas.
    """
    a = margins[:-1]
    slope = np.diff(margins, axis=0)
    zero = np.divide(-a, slope, out=np.zeros_like(a), where=slope != 0)
    left = np.where(slope > 0, zero, 0).max(axis=1).clip(0, 1)
    right = np.where(slope < 0, zero, 1).min(axis=1).clip(0, 1)
    blocked = ((slope == 0) & (a <= 0)).any(axis=1)
    fraction = np.where(blocked, 0, np.maximum(0, right - left)).mean(axis=0)

    best = margins.min(axis=1).max(axis=0)
    for i, j in combinations(range(4), 2):
        change = slope[:, i] - slope[:, j]
        pos = np.divide(
            a[:, j] - a[:, i],
            change,
            out=np.zeros_like(change),
            where=change != 0,
        ).clip(0, 1)
        value = (a + pos[:, None] * slope).min(axis=1)
        best = np.maximum(best, value.max(axis=0))

    # Cuadratura en 16 puntos medios por mitad, transición de 0,5 puntos.
    t = (np.arange(16) + 0.5) / 16
    envelope = (a[..., None] + slope[..., None] * t).min(axis=1)
    soft = (0.5 + 0.5 * np.tanh(envelope / 0.010)).mean(axis=(0, 2))
    return fraction, soft, best


def _features(d, t, x):
    """d y t se indexan por red, luz, video y, en d, ventana de tiempo."""
    start = d[..., 30]
    end = d[..., -2:].mean(axis=-1)
    constraints = np.concatenate([start - 0.10, 0.10 - end], axis=0)
    joint, soft, best = _support(constraints.transpose(1, 0, 2))

    # La mezcla central usa los pesos originales de 370.
    mix = 0.6 * d[0] + 0.4 * d[1]
    initial = mix[:, :, 30]
    last = mix[:, :, -2:].mean(axis=-1)
    drop = initial - last
    # +1 corresponde a una corrección más intensa en el sentido de luz355.
    # Las diferencias se expresan por unidad de corrección.
    drift8 = (initial[2] - initial[0]) / 1.30
    drift_end = (last[2] - last[0]) / 1.30
    # El tramo 8–9,75 s tiene ocho ventanas. El signo es positivo al rellenar.
    delta = -np.diff(mix[1, :, 30:], axis=-1)
    variation = np.abs(delta).sum(axis=-1)
    # Referencias externas y de la falange en densidad óptica de red367.
    refs = x[:, :, 18:20].astype(np.float64)
    change = refs[:, -2:].mean(axis=1) - refs[:, 30]
    return {
        "drop": drop[1],
        "drop_min": (start - end).min(axis=(0, 1)),
        "margin": np.minimum(initial[1] - 0.10, 0.10 - last[1]),
        "margin_best": best,
        "joint": joint,
        "joint_soft": soft,
        "drift8": drift8,
        "drift_end": drift_end,
        "ref_drift": change[:, 0],
        "shaft_drift": change[:, 1],
        "clock": t[:, 1].mean(axis=0),
        "clock_sd": t.std(axis=(0, 1)),
        "drift_drop": drift8 - drift_end,
        "agreement": delta.sum(axis=-1) / (0.005 + variation),
        "reversal": np.maximum(-delta, 0).sum(axis=-1),
        "early_drop": mix[1, :, 24] - initial[1],
        "gap_drop": np.abs((start - end)[0] - (start - end)[1]).max(axis=0),
    }


def infer(inputs):
    """Devuelve dict[str, ndarray(N)] de float64. Procesa hasta 256 a la vez.

    El llamante define los hilos de PyTorch y comprueba el seguimiento válido.
    """
    from red367 import decode

    n = len(inputs["std"][0])
    for name in LIGHTS:
        x, v = inputs[name]
        if x.shape != (n, 38, 26) or v.shape != (n, 10) or not n:
            raise ValueError(f"Dimensiones incompatibles en {name}")
        if not (np.isfinite(x).all() and np.isfinite(v).all()):
            raise ValueError(f"Entrada no finita en {name}")
    groups = []
    for begin in range(0, n, 256):
        block = slice(begin, begin + 256)
        d, t = [], []
        for arm in ARMS:
            views = [
                decode(tuple(a[block] for a in inputs[name]), arm) for name in LIGHTS
            ]
            d.append([r["d"] for r in views])
            t.append([r["t"] for r in views])
        groups.append(
            _features(
                np.asarray(d, float), np.asarray(t, float), inputs["std"][0][block]
            )
        )
    return {key: np.concatenate([g[key] for g in groups]) for key in groups[0]}
