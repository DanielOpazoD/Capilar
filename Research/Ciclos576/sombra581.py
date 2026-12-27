"""Hipótesis óptica retrospectiva de 581. Sin red, identificador, tiempo estimado ni etiquetas.

Tras ver las tres sombras erróneas de 580 se ensayó S >= 1,5 sobre las cifras ya
emitidas. Se usó el prefijo exacto de cada emisión sin conceder otro intento.
En examen se retuvieron 155 de 168 aciertos, incluidos 25 de 25 entre 7,5 y 8 s.
Las dos sombras cayeron, quedó una mixta. En adverso quedaron 22 de 26 aciertos
sin la tercera sombra. En calibración quedaron 166 de 177 y en desarrollo 11 de 12.

La señal busca pequeñas diferencias no polinómicas de evolución entre regiones.
La simulación 576 asigna al tejido un retraso individual irregular y a la sombra
un campo espacial más liso. Es una premisa fuerte. Una recuperación uniforme
puede perderse y una sombra irregular puede superar el criterio. Probar fuera de
esa construcción antes de cambiar la lógica. No es una prueba de perfusión.
"""

import numpy as np

from observacion576 import C

# Anular los cambios en forma de plano, cuenco y silla de montar sobre los 13 puntos.
_U, _V = C.T
_Q = np.stack((np.ones_like(_U), _U, _V, _U * _U, _U * _V, _V * _V), axis=1)
_RESIDUAL = np.eye(13) - _Q @ np.linalg.pinv(_Q)


def _score(a):
    valid = (
        np.isfinite(a).all((1, 2))
        & (a[:, :, 39].min(1) > 0.5)
        & (abs(a) <= 5).all((1, 2))
    )
    a = np.where(valid[:, None, None], a, 0.0).astype(float)
    y = a[:, :, :13] @ _RESIDUAL
    # El residuo del rojo/verde corregido en reposo orienta una fase transitoria.
    # La covariación exige que las diferencias locales aparezcan y luego remitan.
    amp = np.maximum(-a[:, 0, 55], 0.10)
    r = np.clip(-a[:, :, 55] / amp[:, None], 0, 1)
    z = r * (1 - r)

    # Aislar la contribución temporal de la fase frente a una marca estática,
    # la amplitud común y la deriva lineal y cuadrática de los testigos.
    geom = a[:, :, 26]
    ring = a[:, :, 20]
    design = np.stack((np.ones_like(z), geom, ring, ring * ring), 2)
    dt = design.transpose(0, 2, 1)
    projection = np.linalg.solve(dt @ design + 1e-5 * np.eye(design.shape[2]), dt)
    g = z - (design @ (projection @ z[:, :, None]))[:, :, 0]
    energy = np.sum(g**2, 1)
    b = (g[:, None, :] @ y)[:, 0] / (energy[:, None] + 1e-9)
    residual = y - design @ (projection @ y) - g[:, :, None] * b[:, None, :]
    var = np.mean(residual**2, (1, 2))
    scale = np.sqrt(np.mean(b**2, 1))
    score = scale * np.sqrt(energy / (var + 1e-8))
    values = np.column_stack([score, scale / amp, scale, np.sqrt(var)])
    values[~valid] = np.nan
    return values


def evidence(x):
    """Devuelve cuatro vectores. S mide evidencia relativa, no es una probabilidad.

    e es la amplitud irregular normalizada, u la amplitud sin normalizar y
    noise el error RMS restante. No imputar una serie inválida. Para comparar
    S con un umbral se exige que sea finito. Solo pasar el prefijo disponible.
    """
    x = np.asarray(x)
    if x.ndim != 3 or x.shape[1] not in (81, 101) or x.shape[2] != 60:
        raise ValueError("Se esperan lotes de 81 o 101 instantes y 60 canales")
    out = np.empty((len(x), 4))
    for i in range(0, len(x), 256):
        out[i : i + 256] = _score(x[i : i + 256])
    return dict(zip(("S", "e", "u", "noise"), out.T, strict=True))
