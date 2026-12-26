"""Transferencia a otra óptica. Sin red, etiquetas en las observaciones ni ajustes sobre predicciones."""

import numpy as np
from observacion576 import C, R

CASES = (
    "llega",
    "detenida",
    "sombra",
    "copia",
    "extendida",
    "giro",
    "mixta",
    "pendiente",
)
DUR = (1.0, 3.0, 5.0, 6.0, 6.5, 7.0, 7.5, 7.8, 7.999)
XY = np.vstack([C, R])
T = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1
POST = (T >= 0).astype(float)
S = np.maximum(T, 0)
FOOT = np.r_[np.ones(13), np.zeros(8)]


def profile(seed):
    """Potencia baja/normal y grado de cuantificación, cruzados con todos los tiempos."""
    return bool((seed // 8) % 2), (seed // 16) % 3


def level(t, d, exponent):
    x = 9 * (t / d) ** exponent
    return x / (1 + x)


def _center(a):
    return np.round(a - np.median(a[:, :10], axis=1, keepdims=True), 6)


def _measure(rgb, base_tex, roughness, veil, quantum, persistence):
    """Entrada [escena,tiempo,zona,RGB] en códigos fraccionarios. Sin filtros acausales."""
    value = np.clip(rgb, 2, 253)
    green = value[..., 1]
    # Señal de textura como contraste local. La luz aditiva diluye el contraste.
    q = base_tex + roughness - 22 * np.log1p(veil / np.maximum(green - veil, 1.0))
    # Aproximación de compresión de crominancia y persistencia de un fotograma.
    luma = np.sum(value * [0.25, 0.625, 0.125], axis=-1, keepdims=True)
    value = np.round(luma * 32) / 32 + np.round((value - luma) / quantum) * quantum
    if persistence:
        b = value.copy()
        # No se une el reposo con la retirada a través de la oclusión.
        for j, k in ((1, 20), (21, len(T))):
            b[:, j:k] += persistence * (value[:, j - 1 : k - 1] - value[:, j:k])
        value = b
    logs = np.log(value) * 22
    logs[..., 0] -= logs[..., 1]
    logs[..., 2] -= logs[..., 1]
    return _center(logs[..., [0, 2, 1]]), _center(q)


def family(seed, *, on_tissue=None):
    """Ocho escenas pareadas, incluida una réplica observacional exacta de origen distinto."""
    seed = int(seed)
    rng = np.random.default_rng(seed)
    for _ in range(64):
        if on_tissue is None:
            rows = _render(seed, rng)
        else:
            pending = []
            rows = _render(seed, rng, on_tissue=pending.append)
        # Tras muestrear a 10 Hz comprobamos la estabilidad del reposo común.
        # Se vuelve a simular la familia entera, nunca un único gemelo.
        anchor = rows[0][3][:10]
        mad = np.median(np.abs(anchor), axis=0)
        drift = np.abs(np.median(anchor[:5], axis=0) - np.median(anchor[5:], axis=0))
        if np.all(mad <= [0.20, 0.35, 0.35]) and np.all(drift <= [0.33, 0.55, 0.55]):
            if on_tissue is not None:
                # Nunca publicar las etiquetas de una referencia rechazada.
                on_tissue(pending[0])
            return rows
    raise RuntimeError("No se pudo simular una referencia estable")


def _render(seed, rng, *, on_tissue=None):
    U, N = rng.uniform, rng.normal
    low, compression = profile(seed)
    d = U(*DUR[seed % 8 : seed % 8 + 2])
    exponent = U(1.28, 3.1)
    arrival = level(S, d, exponent)
    late = level(S, U(8.03, 10.5), exponent)
    stalled = np.minimum(arrival, U(0.87, 0.8998))
    mixed = np.minimum(arrival, U(0.68, 0.87))
    # Dinámica cinemática y mecánica común, también con circulación interrumpida.
    phase = U(-np.pi, np.pi)
    unwind = POST * np.exp(-S / U(0.17, 0.84))
    hand = np.sin(T[:, None] * U(0.65, 3.25, 2) + U(0, 6, 2)) * U(0.018, 0.15)
    angle = hand + unwind[:, None] * U(-0.47, 0.47, 2)
    gyro = angle + N(0, 0.003, angle.shape).cumsum(0)
    gyro -= gyro[:1].copy()
    # Los pliegues y el relieve cambian durante la descompresión, aun sin relleno.
    residual = (1 + XY @ U(-0.46, 0.46, 2)) * FOOT
    folds = unwind[:, None] * residual * U(-0.45, 0.45)
    rel = angle @ XY.T
    ring_gradient = XY @ U(-0.13, 0.13, 2)
    gain = np.exp(U(-0.18, 0.18) * rel + folds * 0.021 + ring_gradient)
    # Color del tejido sobre una línea de base irregular. El nivel absoluto nunca se exporta.
    green = U(42, 70) if low else U(90, 139)
    albedo = (
        green
        * np.array([U(1.1, 1.33), 1, U(0.69, 0.96)])
        * np.exp(N(0, 0.023, (21, 3)))
    )
    # Deriva en el campo iluminante y fluctuación correlacionada en las tres bandas.
    drift = N(0, 0.00065, (len(T), 1, 3)).cumsum(0) + S[:, None, None] * U(
        -0.0014, 0.0014, (1, 1, 3)
    )
    flicker = 0.007 * np.sin(phase + T * U(0.61, 3.4))
    scene = albedo * gain[..., None] * np.exp(drift + flicker[:, None, None])
    # Brillo móvil común a todas las escenas. La textura desciende con el velo.
    shine = np.exp(
        -U(6, 16)
        * np.sum((XY - (angle * 1.8 + U(-0.6, 0.6, 2))[:, None, :]) ** 2, axis=2)
    )
    veil = green * shine * U(0.002, 0.038)
    field = scene + veil[..., None] * np.array([1.03, 1, 1.08])
    # Espectros expresados en log(R),log(G),log(B), próximos sin ser idénticos.
    amp = U(0.48, 1.48)
    g = U(1.0, 1.57)
    tissue = amp * np.array([g - 1, g, g + U(-0.75, 0.26)]) / 22
    illumination = tissue + amp * U(-0.105, 0.105, 3) / 22
    weights = FOOT * (1 + XY @ U(-0.49, 0.49, 2))
    lag = XY @ U(-0.52, 0.52, 2)
    lag -= np.average(lag, weights=weights)

    def local(y):
        return (POST * (1 - y))[:, None] * weights * (1 - y[:, None] * lag)

    # El promedio ponderado conserva el nivel programado antes de pasar por la cámara.
    levels = np.stack(
        [
            arrival,
            stalled,
            np.zeros_like(T),
            np.zeros_like(T),
            np.zeros_like(T),
            np.zeros_like(T),
            mixed,
            late,
        ]
    )
    bio = np.stack([local(y) for y in levels])
    bio[[2, 3, 4, 5]] = 0
    if on_tissue is not None:
        on_tissue(bio[:, 20:, :13, None] * tissue)
    light = np.zeros_like(bio)
    front = np.sin(T * U(0.46, 1.46) + phase)[:, None] * (XY @ U(-0.52, 0.52, 2))
    envelope = (POST * (1 - arrival))[:, None]
    light[2] = envelope * weights * (1 + front)
    light[4] = envelope * (1 + XY @ U(-0.4, 0.4, 2))
    light[5] = envelope * weights * (1 + np.tanh(3 * rel) * U(0.16, 0.44))
    light[6] = (local(arrival) - local(mixed)) * (1 + 0.3 * front)
    rgb = field + scene * np.expm1(
        bio[..., None] * tissue + light[..., None] * illumination
    )
    # Misma innovación aleatoria antes de cuantizar para todos los gemelos.
    rgb += N(0, 1, scene.shape) * (0.028 + 0.018 * np.sqrt(rgb / 100))
    q0 = folds + 0.19 * rel + N(0, 0.135 if low else 0.061, rel.shape)
    z, q = _measure(
        rgb,
        q0,
        0.08 * front,
        veil,
        (1 / 32, 1 / 8, 1 / 4)[compression],
        (0, 0.08, 0.22)[compression],
    )
    # Intervención límite. Por construcción, la causa no es observable por el lector pasivo.
    z[3] = z[0]
    q[3] = q[0]
    return [
        (
            kind,
            float(d) if i == 0 else 0.0,
            levels[i, 20:].copy(),
            z[i].copy(),
            q[i].copy(),
            gyro.copy(),
        )
        for i, kind in enumerate(CASES)
    ]
