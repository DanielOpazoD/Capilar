"""Examen de transferencia de una cámara pasiva con dos fuentes ambientales.

Los ocho contrafactuales comparten tejido basal, ruido, postura de cámara,
parpadeo de luz y relajación mecánica. El giro extra es del dedo y no se
registra en el giroscopio. En el control mixto una variación adversaria de
la luz enmascara parte de la recuperación ausente. Se conservan las 21
zonas de Directa 570. El lector ve una única exposición por instante.

Son medias sintéticas de parches. Las curvas tonales, la fase por fila y
la textura son aproximaciones. No se simulan el sensor completo, la
oclusión durante la retirada ni el seguimiento del tejido. Las amplitudes
no están calibradas frente a un iPhone físico. Las duraciones y la mezcla
de escenas sirven para tensar el modelo, sin significado poblacional.
"""

import numpy as np
from dominio596 import CASES, DUR, TIME, XY
from fisica590 import normals, unit

T = TIME[:, None]
POST = (T >= 0).astype(float)
S = np.maximum(T, 0)


def _response(t, d, power, rate):
    """Dos fases progresivas con cruce exacto al 90 % en d."""
    u = np.power(t / d, power)
    return -np.expm1(-np.log(10) * u * (1 + rate) / (1 + rate * u))


def _stall(y, bound):
    # La derivada es continua al comenzar a frenar. No hay saltos de nivel.
    knee = bound - 0.10
    return np.minimum(y, knee) - 0.1 * np.expm1(-10 * np.maximum(y - knee, 0))


def _footprint(rng):
    """Amplitud local y retardo relativo, con media ponderada de retardo nula."""
    u = rng.uniform
    a = u(-np.pi, np.pi)
    v = (XY - u(-0.1, 0.1, 2)) @ np.array(
        [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    )
    radius = np.sum((v / [u(0.59, 0.81), u(0.71, 0.89)]) ** 2, axis=1)
    w = (1 + v @ u(-0.22, 0.22, 2)) / (1 + np.exp((radius - 1) / u(0.12, 0.27)))
    # La periferia puede recibir parte de la presión. El objetivo sigue
    # siendo la recuperación media de los 13 centros, ponderada por amplitud.
    lag = v @ u(-0.49, 0.49, 2) + u(-0.21, 0.21) * (radius - 0.5)
    lag -= np.average(lag[:13], weights=w[:13])
    lag *= u(0.10, 0.82) / np.max(np.abs(lag))
    return w, lag


def _capture(diffuse, spec, strain, rng, *, on_response=None):
    # Respuesta de cámara con hombro. La transmisión de la textura depende
    # del gradiente local de la curva tonal y de la proporción difusa.
    u = rng.uniform
    gamma, shoulder, floor = u(0.50, 0.77), u(0.15, 0.82), u(0.001, 0.005)
    if on_response is not None:
        on_response(gamma, shoulder, floor)
    radiance = diffuse + spec + floor
    shaped = radiance / (1 + shoulder * radiance)
    code = 255 * shaped**gamma
    noise = rng.normal(size=code.shape[1:]) * u(0.013, 0.061)
    level = np.clip(np.rint(729 * (code + noise)) / 729, 1, 254)
    green = radiance[..., 1]
    slope = gamma * diffuse[..., 1] / (green * (1 + shoulder * green))
    cv = u(0.065, 0.17, 21) * slope * np.exp(strain / 22)
    texture = 22 * np.log(np.hypot(cv * code[..., 1], 1 / np.sqrt(12)) / level[..., 1])
    texture += rng.normal(0, u(0.025, 0.11), size=texture.shape[1:])
    logs = 22 * np.log(level)
    g = logs[..., 1]
    color = np.stack((logs[..., 0] - g, logs[..., 2] - g, g), axis=-1)
    return tuple(
        a - np.median(a[:, :10], axis=1, keepdims=True) for a in (color, texture)
    )


def family(seed, *, on_tissue=None):
    """Una llegada, seis controles y un cruce tardío. Cada fila contiene caso, d, curva, z, q, pos."""
    seed = int(seed)
    rng = np.random.default_rng([602, 570, seed])
    u = rng.uniform
    d = u(*DUR[seed % 8 : seed % 8 + 2])
    power, rate = u(0.71, 2.17), u(0.035, 0.33)
    full = _response(S, d, power, rate)
    slow = _response(S, u(8.02, 10.5), power, rate)
    levels = np.zeros((8, len(T), 1))
    levels[[0, 1, 6, 7]] = [
        full,
        _stall(full, u(0.861, 0.8998)),
        _stall(full, u(0.75, 0.894)),
        slow,
    ]
    envelope = POST * (1 - full)
    w, lag = _footprint(rng)
    deficit = POST * w * (1 - levels) * (1 - levels * lag)
    deficit[2:6] = 0
    # Firma individual de absorción y dos luces con cromaticidades diferentes.
    amp = u(0.040, 0.128)
    pigment = amp * np.array([u(0.07, 0.43), 1, u(0.29, 1.1)])
    skin = np.array([u(0.32, 0.57), u(0.17, 0.30), u(0.096, 0.2)])
    skin = skin * np.exp(rng.normal(0, 0.042, (21, 3)))
    warm = np.array([u(1.08, 1.47), 1, u(0.55, 0.95)])
    cool = np.array([u(0.54, 0.94), 1, u(1.08, 1.51)])
    # Postura observada del teléfono y oscilación no observada del tejido.
    phase = u(-np.pi, np.pi, 2)
    motion = np.sin(T * u(1.1, 4.4, 2) + phase) * u(0.015, 0.18, 2)
    unwind = POST * np.exp(-S / u(0.18, 0.78))
    motion += unwind * u(-0.29, 0.29, 2)
    gyro = motion + rng.normal(0, 0.002, motion.shape).cumsum(axis=0)
    gyro -= gyro[:1].copy()
    finger = np.sin(T * u(0.48, 1.85, 2) - phase) * u(0.055, 0.46, 2)
    tilt = np.broadcast_to(finger - motion, (8, len(T), 2)).copy()
    tilt[5] += envelope * u(-5.2, 5.2, 2)
    tilt = np.deg2rad(tilt)
    n = normals(XY, np.array([u(1.2, 1.88), u(1.37, 2.35), u(0.92, 1.32)]))
    view = unit(np.concatenate((tilt, np.ones_like(tilt[..., :1])), axis=-1))
    source_a = unit(view + [u(0.27, 0.84), u(-0.65, 0.23), 0])
    source_b = unit(view + [u(-0.85, -0.2), u(-0.22, 0.68), 0])
    g1 = (source_a @ n.T).clip(min=0)
    g2 = (source_b @ n.T).clip(min=0)
    # Barrido de sombra suave y batido de una luz regulada. La fase cambia
    # entre las filas de la imagen, de forma común a todas las escenas.
    x, y = XY.T
    edge = x * np.cos(phase[0]) + y * np.sin(phase[0])
    border = 0.52 * np.sin(u(0.3, 1.9) * T + phase[1])
    mask = 1 / (1 + np.exp((edge - border) / u(0.15, 0.49)))
    flicker = np.sin(2 * np.pi * u(0.32, 4.7) * T + u(-2, 2) * edge + phase[0])
    g1 *= 1 - u(0.004, 0.037) * mask
    g2 *= 1 + u(0.001, 0.013) * flicker
    g1[2] *= 1 - u(0.09, 0.30) * envelope * w * (0.75 + 0.25 * mask)
    g2[4] *= 1 + u(0.08, 0.32) * envelope * (1 + 0.18 * edge)
    blend = u(0.27, 0.67)
    light = 0.21 + 0.92 * (
        blend * g1[..., None] * warm + (1 - blend) * g2[..., None] * cool
    )
    # Una perturbación local de la luz compensa parte del déficit residual.
    # El centro aparente se desplaza con la sombra ambiental.
    diff = (deficit[0] - deficit[6]) * (0.86 + 0.28 * mask)
    light[6] *= np.exp(diff[..., None] * pigment * u(0.68, 1.24, 3))
    strain = unwind * w * u(-0.46, 0.46) + 1.7 * (tilt @ XY.T)
    diffuse = (
        skin * light * np.exp(deficit[..., None] * pigment + strain[..., None] / 32)
    )
    gloss = (unit(view + source_a) @ n.T).clip(min=0) ** u(15, 76)
    spec = gloss[..., None] * warm * u(0.001, 0.027)
    secondary = (unit(view[3] + source_b[3]) @ n.T).clip(min=0) ** u(6, 33)
    spec[3] += (secondary * envelope)[..., None] * cool * u(0.009, 0.062)
    if on_tissue is None:
        z, q = _capture(diffuse, spec, strain, rng)
    else:
        def reference(gamma, shoulder, floor):
            # Irradiancia blanca unitaria, postura fija y misma curva tonal.
            def log_code(value):
                a = value + floor
                return gamma * np.log(a / (1 + shoulder * a))

            baseline = skin[:13]
            changed = baseline * np.exp(deficit[:, 20:, :13, None] * pigment)
            on_tissue(log_code(changed) - log_code(baseline))

        z, q = _capture(diffuse, spec, strain, rng, on_response=reference)
    return [
        (
            name,
            float(d) if i == 0 else 0.0,
            levels[i, 20:, 0].copy(),
            z[i],
            q[i],
            gyro.copy(),
        )
        for i, name in enumerate(CASES)
    ]
