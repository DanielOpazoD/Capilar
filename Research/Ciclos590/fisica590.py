"""Render pareado en 21 parches. El brazo cross es un contrafactual, nunca un sensor del iPhone.

La superficie es elipsoidal. La cámara mide la suma de radiancia difusa y un
lóbulo especular RGB antes de la curva de respuesta. La toma auxiliar ideal
elimina *solo* el lóbulo, sin introducir más fotones, ruido o tiempos. No
modela la atenuación ni la fuga de dos polarizadores reales.
"""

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
CENTRAL = (np.arange(21) < 13).astype(float)


def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def normals(xy, axes):
    """Normales al elipsoide x²/a²+y²/b²+z²/c²=1, sin usar las etiquetas."""
    uv = xy / axes[:2]
    return unit(np.c_[uv, np.sqrt(1 - (uv**2).sum(1))] / axes)


def rgb_exponent(log_color):
    """Inversa de (log R/G, log B/G, log G), para una perturbación en log."""
    a, b, g = log_color
    return np.array([a + g, g, b + g])


def relative(value):
    return value - np.median(value[..., :10, :, :], axis=-3, keepdims=True)


def sensor(diffuse, spec, gamma, noise, texture):
    """Perfil no lineal local. Mismos restos de lectura en los gemelos."""
    encoding = 22 * gamma
    diffuse_log = np.log(diffuse) * encoding
    full = np.log(diffuse + spec) * encoding
    # El brillo especular disminuye el contraste relativo de la textura verde.
    q = texture + (diffuse_log[..., 1] - full[..., 1]) / gamma
    q -= np.median(q[:, :10], axis=1, keepdims=True)

    def color(a):
        green = a[..., 1].copy()
        a[..., :2] = a[..., ::2] - a[..., 1:2]
        a[..., 2] = green
        return relative(a + noise)

    return color(full), q, color(diffuse_log)


def family(seed, shift=False, *, on_tissue=None):
    """8 escenas con una sola piel, movimiento de fondo, cámara y ruido.

    T90 define la fracción latente media ponderada por amplitud en las 13
    zonas presionadas. Solo llega tiene T90 en los primeros ocho segundos.
    """
    rng = np.random.default_rng([590, seed])
    u = rng.uniform
    dur = u(
        *[
            (1, 3),
            (3, 5),
            (5, 6),
            (6, 6.5),
            (6.5, 7),
            (7, 7.5),
            (7.5, 7.8),
            (7.8, 7.99),
        ][seed % 8]
    )
    shape = u(0.62, 2.1) if shift else u(0.72, 1.95)
    mix = u(0.06, 0.42)
    branch = rng.integers(3)

    def response(seconds):
        x = T.clip(min=0) / seconds
        f = x**shape
        if shift or branch == 1:
            alt = (
                np.log1p(2 * x) / np.log(3)
                if branch != 2
                else np.expm1(1.1 * x) / np.expm1(1.1)
            )
            f = (1 - mix) * f + mix * alt
        return 1 - 10 ** (-f)

    p = response(dur)
    stop = np.minimum(p, u(0.875 if shift else 0.88, 0.8998))
    slow = response(u(8.01, 10.8))
    partial = np.minimum(1 - (1 - p) ** u(0.8, 1.12), u(0.76, 0.898))
    levels = np.zeros((8, 121, 1))
    levels[[0, 1, 6, 7]] = [p, stop, partial, slow]
    weight = 1 + XY @ u(-0.38, 0.38, 2)
    lag = XY @ u(-0.5, 0.5, 2) + u(-0.09, 0.09, 21)
    lag -= np.average(lag[:13], weights=weight[:13])
    deficit = POST * (1 - levels) * (1 - lag * levels) * weight * CENTRAL
    deficit[2:6] = 0
    profile = POST * (1 - p)
    # La dispersión espectral individual afecta a todas las escenas de igual manera.
    gamma = u(0.43, 0.74) if shift else u(0.49, 0.66)
    amp = u(0.42, 1.65)
    signature = np.array([-1, u(-0.85, 0.37), u(0.94, 1.67)]) * amp
    chroma = rgb_exponent(signature) / (22 * gamma)
    axes = np.array([u(1.13, 1.96), u(1.42, 2.5), u(0.89, 1.35)])
    n = normals(XY, axes)
    phase = T * u(0.55, 3.8) + u(0, 6.28)
    pose = u(0.018, 0.215) * np.sin(T * u(1.9, 5.8, 2) + u(0, 6.28, 2))
    pose += POST * u(-0.14, 0.14, 2) * np.exp(-T.clip(min=0) / u(1, 5))
    if rng.random() < 0.5:
        pose *= u(0.006, 0.053)
    if rng.random() < 0.38:
        pose += POST * (1 - response(u(1, 9))) * u(-0.82, 0.82, 2)
    # Giro de la cámara frente a un dedo cuya oscilación propia no mide el giroscopio.
    drift = u(0.02, 0.92 if shift else 0.41) * np.sin(0.71 * phase + u(-3, 3, 2))
    seen = np.broadcast_to(pose, (8, 121, 2)).copy()
    seen[5] += profile * u(-2.8, 2.8, 2)
    position = seen + rng.normal(0, 0.006 if shift else 0.002, (121, 2))
    if seed % 19 == 0:
        position[:] = np.nan
    incidence = np.deg2rad(seen + drift)
    # Aproximación para ángulos pequeños, inclinación de la fuente y de la cámara.
    slope = u(-0.48, 0.48, 2)
    torch = u(0, 0.8)
    one = np.ones_like(incidence[..., :1])
    view = unit(np.concatenate((incidence, one), axis=-1))
    light = unit(np.concatenate((slope + torch * incidence, one), axis=-1))
    half = unit(light + view)
    factor = u(0.33, 0.78)
    irradiance = 1 - factor + factor * (light @ n.T).clip(min=0)
    power = u(9, 160) if shift else u(18, 104)
    highlight = (half @ n.T).clip(min=0) ** power
    skin = np.array([u(0.34, 0.58), u(0.17, 0.33), u(0.1, 0.26)]) * u(0.76, 1.17)
    skin = skin[None, :] * u(0.94, 1.06, (21, 3))
    tint = np.array([u(0.72, 1.38), 1, u(0.72, 1.38)])
    # Campo común, derivas breves y sombra móvil de color.
    hue = u(0.006, 0.15) * np.sin(phase) * (1 + XY @ u(-0.55, 0.55, 2))
    gray = u(0.05, 0.47) * np.cos(0.65 * phase - 0.5 * XY[:, 0] + XY[:, 1])
    scene = gray[..., None] + hue[..., None] * np.array([1, 0, -0.51])
    move = np.exp(
        -u(1.4, 5) * ((XY[:, 0] - 0.38 * np.sin(phase)) ** 2 + (XY[:, 1] - 0.22) ** 2)
    )
    scene += move[..., None] * u(-0.16, 0.16, 3)
    # Aumentar la dificultad sin reservar las perturbaciones a los controles.
    if rng.random() < (0.44 if shift else 0.28):
        scene += (POST * (1 - response(u(1.1, 9.5))) * move)[..., None] * u(
            -0.38, 0.38, 3
        )
    local = scene / (22 * gamma) + deficit[..., None] * chroma
    # Una sombra de color puede imitar R/G y afectar a G en sentido opuesto.
    bias = u(0.05, 0.92)
    footprint = weight * CENTRAL * (1 + bias * np.sin(phase) * (XY @ u(-0.7, 0.7, 2)))
    shadow_color = signature.copy()
    shadow_color[1:] += amp * u(-0.45, 0.45, 2)
    if rng.random() < 0.55:
        shadow_color[2] *= -1
    local[2] += (
        (profile * footprint)[..., None] * rgb_exponent(shadow_color) / (22 * gamma)
    )
    # En el control extendido el mismo cambio de luz alcanza a los testigos.
    local[4] += (profile * weight)[..., None] * chroma
    # Luz local que compensa en parte una recuperación interrumpida.
    missing = profile * weight * CENTRAL * (1 - lag * p) - deficit[6]
    local[6] += missing[..., None] * chroma * u(0.77, 1.16, 3)
    diffuse = irradiance[..., None] * skin * np.exp(local)
    spec = (u(0.001, 0.115 if shift else 0.067) * highlight)[..., None] * tint
    # Lóbulo adicional móvil de una fuente fuera de cuadro.
    extra = unit(
        np.c_[
            u(-0.14, 0.14, 2) + np.sin(0.55 * phase) * u(-0.14, 0.14, 2), np.ones(121)
        ]
    )
    spot = (extra @ n.T).clip(min=0) ** u(9, 64)
    spec[3] += (u(0.01, 0.12) * profile * spot)[..., None] * u(0.73, 1.28, 3)
    noise = rng.normal(0, u(0.004, 0.034) if shift else u(0.002, 0.024), (121, 21, 3))
    texture = rng.normal(0, u(0.05, 0.18) if shift else u(0.014, 0.129), (121, 21))
    texture += 0.02 * np.sin(phase) + 0.013 * pose[:, 0:1]
    z, q, cross = sensor(diffuse, spec, gamma, noise, texture)
    if on_tissue is not None:
        on_tissue(deficit[:, 20:, :13, None] * chroma * gamma)
    if seed % 23 == 0:
        q.fill(0)
    return [
        (
            name,
            dur if i == 0 else 0.0,
            levels[i, 20:, 0],
            z[i],
            q[i],
            position[i],
            cross[i],
        )
        for i, name in enumerate(CASES)
    ]
