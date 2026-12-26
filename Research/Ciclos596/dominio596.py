"""Aproximación por momentos de la captura 570 de Banco594, con dominio móvil."""

import numpy as np
from observacion576 import C, R

CASES = (
    "llega",
    "detenida",
    "sombra",
    "reflejo",
    "extendida",
    "giro",
    "mixta",
    "pendiente",
)
XY = np.vstack((C, R))
TIME = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1
T = TIME[:, None]
POST = (T >= 0).astype(float)
CORE = (np.arange(21) < 13).astype(float)
DUR = (1.0, 3.0, 5.0, 6.0, 6.5, 7.0, 7.5, 7.8, 7.999)


def response(seconds, gamma, mix):
    x = np.maximum(T, 0) / seconds
    return 1 - 10 ** (-((1 - mix) * x**gamma + mix * x ** (2.15 - 0.45 * gamma)))


def camera(diffuse, additive, noise, movement, sd):
    """Medias de 729 píxeles BGRA. La radiancia aditiva no aumenta la textura."""
    rgb = np.rint(729 * (diffuse + additive + noise)).clip(729, 254 * 729) / 729
    # Variación del verde con ruido de redondeo aproximado, previo a centrar.
    cv = np.sqrt((sd * diffuse[..., 1]) ** 2 + 1 / 6) / rgb[..., 1]
    q = 22 * np.log(cv) + movement
    z = 22 * np.log(rgb)
    green = z[..., 1].copy()
    z[..., :2] = z[..., ::2] - green[..., None]
    z[..., 2] = green
    # Primer segundo antes de comprimir. El muestreo aquí ya está a 10 Hz.
    q -= np.median(q[:, :10], axis=1, keepdims=True)
    z -= np.median(z[:, :10], axis=1, keepdims=True)
    return z, q


def family(seed, shift=False, *, on_tissue=None):
    """Ocho observaciones, ruido pareado y nivel medio del mismo tejido."""
    rng = np.random.default_rng([596, seed, 570])
    un = rng.uniform
    dur = un(*DUR[seed % 8 : seed % 8 + 2])
    gamma = un(0.57, 1.96) if shift else un(0.68, 1.82)
    mix = un(0.18, 0.78) if shift else un(0.25, 0.65)
    p = response(dur, gamma, mix)
    stop = np.minimum(p, un(0.868 if shift else 0.88, 0.8998))
    late = response(un(8.011, 10.6), gamma, mix)
    cut = np.minimum(p, un(0.825, 0.899))
    x, y = XY.T
    a, b = un(0, 2 * np.pi, 2)
    axis = 1.5 * (np.cos(a) * x + np.sin(a) * y)
    lag = un(0.02, 0.62) if rng.random() > 0.23 else 0.0
    place = lag * axis
    if shift:
        place += un(-0.08, 0.08, 21)
        place -= place[:13].mean()

    def missing(f):
        # El desfase medio de las 13 zonas es nulo a todo tiempo.
        return POST * (1 - f) * (1 - place * f)

    full = missing(p)
    u = un(0.6, 0.85) if rng.random() < 0.50 else 1.0
    rate = un(2.4, 4.8)
    scale = un(0.5, 1.0)
    amp = un(0.023, 0.079)
    hue = np.array([un(0.08, 0.44), 1.0, un(0.39, 1.23)])
    patch = amp * (1 + un(0.13, 0.26) * (x * np.sin(b) + y * np.cos(b)))
    lightbase = patch * CORE
    # La cámara se mueve en todas las causas. El índice 5 incluye además un giro
    # de relajación que proyecta un cambio de iluminación sobre la zona central.
    angle = un(0.002, 0.009) if rng.random() < 0.5 else un(0.063, 0.15)
    pitch = angle * (np.sin(rate * T + b) + 0.18 * np.cos(1.7 * T + a))
    roll = angle * (0.84 * np.sin((rate + 1.12) * T + a) - 0.12 * np.cos(2.17 * T + b))
    if rng.random() < 0.17:
        pitch += POST * (1 - response(un(1.5, 8.8), gamma, mix)) * un(-0.45, 0.45)
    pose = np.broadcast_to(np.c_[pitch, roll], (8, 121, 2)).copy()
    pose[5, :, 0] += scale * (POST * (1 - p))[:, 0]
    phase = T * un(0.68, 2.85)
    common = (0.008 * np.sin(phase + b) + 0.002 * np.cos(0.7 * T + a)) * (
        1 + un(0.16, 0.37) * axis
    )
    if rng.random() < 0.32:
        common += (
            POST
            * un(0.008, 0.026)
            * np.sin(1.08 * T + b)
            * (1 - np.exp(-1.8 * T.clip(min=0)))
        )
    spectral = 0.0028 * np.sin(1.3 * phase + a) * (1 + 0.18 * y - 0.16 * x)
    spot = np.exp(-2.7 * ((x - 0.48 * np.cos(phase + b)) ** 2 + (y + 0.18) ** 2))
    local = spot * (un(0.0025, 0.0065) if rng.random() < 0.53 else 0)
    scene = u * (
        common[..., None]
        + spectral[..., None] * [0.77, -0.41, 0.16]
        + local[..., None] * [0.32, 1, 0.43]
    )
    if shift:
        scene += np.sin(0.6 * phase + b)[..., None] * un(-0.003, 0.003, (21, 3))
    # Campo cromático por causa. Rotar la cámara afecta a la señal y al giroscopio.
    drive = u * (pose[:, :, 0:1] + 0.19 * pose[:, :, 1:2]) / scale * lightbase
    drive[0] += full * lightbase
    drive[1] += missing(stop) * lightbase
    drive[6] += missing(cut) * lightbase
    drive[7] += missing(late) * lightbase
    drive[4] += full * patch * un(0.82, 1.14)
    if rng.random() < 0.24:
        ids = 13 + rng.choice(8, 3, replace=False)
        drive[:, :, ids] += full[:, ids] * patch[ids] * un(0.18, 0.36)
    color = scene + drive[..., None] * hue
    lobe = np.exp(-1.65 * ((x - 0.36 * np.sin(0.84 * T + b)) ** 2 + (y + 0.1) ** 2))
    shadow = POST * (1 - p) * u * lightbase * (0.62 + 0.52 * lobe)
    color[2] += shadow[..., None] * (0.84 * hue + 0.16 * np.array([0.17, 1.0, 0.66]))
    # Límite causal. Una perturbación local compensa la parte de color que falta.
    compensation = (full - missing(cut)) * lightbase
    color[6] += compensation[..., None] * hue * un(0.74, 1.26, 3)
    # Componente especular que se desplaza sobre una superficie curva.
    nx = 0.74 * x + 0.11 * y
    ny = 0.50 * y - 0.08 * x
    nz = np.sqrt(1 - nx**2 - ny**2)
    hx = 0.38 * np.sin(0.65 * phase + a) + np.deg2rad(pose[:, :, 0:1])
    hy = 0.18 * np.cos(phase + b) + np.deg2rad(pose[:, :, 1:2])
    hz = np.sqrt(1 - hx * hx - hy * hy)
    shine = np.exp((nx * hx + ny * hy + nz * hz - 1) / (un(0.135, 0.41) ** 2))
    emitter = np.array([un(0.82, 1.11), 1.0, un(0.68, 1.07)])
    add = un(0.12, 1.75) * shine[..., None] * emitter
    if rng.random() < 0.5:
        add[3] += (u * full * lightbase)[..., None] * hue * [167, 133, 67]
    else:
        add[3] += (129 * full * lightbase * (0.61 + 0.39 * shine[3]))[..., None] * [
            0.32,
            1.0,
            0.46,
        ]
    if rng.random() < 0.14:
        pulse = (
            np.exp(-0.5 * ((T - un(0.3, 4.1) - 0.39 * x) / un(0.09, 0.56)) ** 2) * POST
        )
        add += pulse[..., None] * emitter * un(0.35, 3.0)
    skin = np.tile([167.5, 133.5, 67.0], (21, 1))
    skin[:, :2] += rng.normal(0, 2.6, (21, 1))
    skin *= un(0.69, 1.15, 3) if shift else un(0.94, 1.055, 3)
    noise = rng.normal(0, un(0.008, 0.075 if shift else 0.031), (121, 21, 3))
    move = rng.normal(0, un(0.035, 0.165 if shift else 0.10), (121, 21))
    move += POST * (0.35 + np.sin(rate * T + b)) * un(-0.06, 0.06, 21)
    sd = un(6.0, 12.0, 21) / skin[:, 1]
    z, q = camera(skin * np.exp(color), add, noise, move, sd)
    pos = pose - pose[:, :1] + rng.normal(0, 0.0008 if shift else 0.00019, (121, 2))
    if rng.random() < 0.035:
        pos[:] = np.nan
    zero = np.zeros_like(p)
    levels = (p, stop, zero, zero, zero, zero, cut, late)
    if on_tissue is not None:
        # Solo la fuente tisular. La rotación y la compensación son ópticas.
        tissue = np.zeros_like(drive)
        tissue[[0, 1, 6, 7]] = np.stack(
            [full, missing(stop), missing(cut), missing(late)]
        ) * lightbase
        on_tissue(tissue[:, 20:, :13, None] * hue)
    return [
        (name, dur if i == 0 else 0.0, levels[i][20:, 0].copy(), z[i], q[i], pos[i])
        for i, name in enumerate(CASES)
    ]
