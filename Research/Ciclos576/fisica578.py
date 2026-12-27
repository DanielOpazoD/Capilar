"""Reloj de investigación. Un lote de observaciones 570 entra, un T90 o NaN por toma sale."""

from functools import lru_cache

import numpy as np

_T = np.arange(81) * 0.1
_PESO_REPOSO = 2.0


@lru_cache(maxsize=1)
def _plantillas():
    tiempo, forma = np.meshgrid(np.arange(1, 9.11, 0.1), np.arange(0.65, 2.101, 0.05))
    tiempo = tiempo.ravel()
    residuo = 10 ** (-((_T / tiempo[:, None]) ** forma.ravel()[:, None]))
    # La alternativa puede llegar al límite del 90 %, pero no lo sobrepasa.
    modelos = np.r_[residuo, np.maximum(0.10, residuo)]
    centrados = modelos - modelos.sum(1, keepdims=True) / (81 + _PESO_REPOSO)
    # Con una penalización cuadrática del intercepto se conserva la solución lineal
    # cerrada para la amplitud y se pueden comparar todas las hipótesis en un producto.
    norma = np.sqrt((centrados * modelos).sum(1, keepdims=True))
    return tiempo, residuo, np.ascontiguousarray((centrados / norma).T)


def _ajuste(y):
    tiempo, residuo, predictores = _plantillas()
    libre, detenida = np.split(y @ predictores, 2, axis=1)
    j = libre.argmax(1)
    r = residuo[j]
    u = r - r.sum(1, keepdims=True) / (81 + _PESO_REPOSO)
    amplitud = (y * u).sum(1) / (r * u).sum(1)
    fondo = (y - amplitud[:, None] * r).sum(1) / (81 + _PESO_REPOSO)
    error = np.mean((y - fondo[:, None] - amplitud[:, None] * r) ** 2, 1) ** 0.5
    # Diferencia de residuos penalizados, en unidades de ruido con un suelo del 1 %.
    # No presupone independencia de los cuadros ni es una probabilidad.
    margen = (libre.max(1) ** 2 - detenida.max(1) ** 2) / np.maximum(0.0001, error**2)
    return tiempo[j], r, amplitud, fondo, error, margen


def _gradiente(x, a, r):
    # Proyectar el contraste 2D de las 13 regiones sobre tres patrones por toma.
    # Los dos primeros absorben un fondo y un campo que se limita a cambiar de escala.
    grad = -x[:, :, 29:31] / a[:, None, None]
    directo = -x[:, :, 32] / a[:, None]
    base = np.stack([np.ones_like(directo), directo, r * (1 - r)], 2)
    transpuesta = base.transpose(0, 2, 1)
    coef = np.linalg.solve(transpuesta @ base + np.eye(3) * 1e-7, transpuesta @ grad)
    fuerza = np.linalg.norm(coef[:, 2], axis=1)
    dispersion = np.sqrt(np.mean((grad - base @ coef) ** 2, (1, 2)))
    relacion = fuerza / np.maximum(0.002, dispersion)
    return (relacion > 12) & (fuerza > 0.13) & (fuerza < 0.76)


def _textura(x, g):
    centro = x[:, :, 40]
    tramos = centro.reshape(len(x), 9, 9).mean(2)
    escala = np.maximum(0.005, x[:, :, 41].mean(1))
    pico = abs(tramos).max(1)
    deriva = abs(centro[:, -6:].mean(1) - centro[:, :6].mean(1))
    return (
        (abs(centro).max(1) > 0.001)
        & (pico / g < 0.050)
        & (deriva / g < 0.045)
        & (np.ptp(tramos, axis=1) / escala < 0.8)
        & (pico / escala < 0.68)
    )


def _lote(x):
    # Ningún dato perdido se interpreta como una cámara inmóvil.
    validas = (
        np.isfinite(x).all((1, 2))
        & (x[:, 0, 48] > 0.5)
        & (x[:, :, 39].min(1) > 0.5)
        & (abs(x) <= 5).all((1, 2))
    )
    x = np.where(validas[:, None, None], x, 0.0).astype(float)
    giro = np.linalg.norm(x[:, :, 46:48], axis=2).max(1)
    quieta = giro < 0.075
    soporte, antes, despues = x[:, 0, 49], x[:, 0, 50], x[:, 0, 51]
    fiable = quieta | ((soporte > 0.011) & (giro < 0.40) & (despues < antes))
    # En reposo angular se usa el contraste respecto de los testigos, sin regresión
    # angular. Si el teléfono se mueve se exige una mejora fuera de la ventana de ajuste.
    rgb = np.where(quieta[:, None, None], x[:, :, 32:35], x[:, :, 55:58])
    a = np.maximum(0.1, -rgb[:, 0, 0])
    g = np.maximum(0.1, rgb[:, 0, 2])
    rojo = -rgb[:, :, 0] / a[:, None]
    verde = rgb[:, :, 2] / g[:, None]
    azul0 = -rgb[:, 0, 1]
    escala = np.maximum(abs(azul0), 0.06) * np.where(azul0 >= 0, 1, -1)
    azul = -rgb[:, :, 1] / escala[:, None]
    peso = np.where(abs(azul0) < 0.18, 0, np.minimum(0.55, (azul0 / a) ** 2))[:, None]
    y = (rojo + peso * azul) / (1 + peso)
    d, r, amplitud, fondo, error, margen = _ajuste(y)
    fin = y[:, -3:].mean(1)
    dispersa = np.where(quieta[:, None], x[:, :, 38], x[:, :, 59]).mean(1)
    concuerda = np.sqrt(np.mean((rojo - verde) ** 2, 1))
    ok = (
        validas
        & fiable
        & (np.where(quieta, antes, despues) / a < 0.055)
        & (a > 0.3)
        & (g > 0.3)
        & _textura(x, g)
        & _gradiente(x, a, r)
        & (dispersa < 0.05)
        & (concuerda < 0.054)
        & (error < 0.021)
        & (abs(fondo) < 0.035)
        & (abs(amplitud - 1) < 0.06)
        & (margen > 10)
        & (fin < 0.095)
        & (fin - fondo < 0.095 * amplitud)
        & (verde[:, -5:].mean(1) < 0.11)
        & (d <= 8)
    )
    return np.where(ok, np.round(d, 1), np.nan)


def estimar(x):
    """T90 de laboratorio en segundos o NaN. Entrada de observacion570.features."""
    x = np.asarray(x)
    if x.shape[1:] != (81, 60):
        raise ValueError("Se esperan 81 instantes y 60 canales por toma")
    salida = np.full(len(x), np.nan)
    for i in range(0, len(x), 256):
        salida[i : i + 256] = _lote(x[i : i + 256])
    return salida
