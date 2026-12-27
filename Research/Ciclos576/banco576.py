"""Generación de mediciones ópticas y giro. Las condiciones por familia comparten ruido y movimiento."""

from hashlib import sha256
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from observacion576 import HERE, WORK, NT, N, C, R, features

BLOCKS = {
    "entrena": (5760000, 3072),
    "verifica": (5764000, 320),
    "calibra": (5765000, 640),
    "examen": (5766000, 640),
    "adverso": (5767000, 640),
}
CASES = (
    "llega",
    "detenida",
    "sombra",
    "aditiva",
    "extendida",
    "giro",
    "mixta",
    "pendiente",
)
XY = np.vstack((C, R))
TIME = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1
T = TIME[:, None]
POST = (T >= 0).astype(float)


def family(seed, shift=False, quiet=None):
    rng = np.random.default_rng(seed)
    rnd = rng.uniform
    if quiet is None:
        quiet = bool((seed // 8) % 2)
    tag = int(rng.integers(0, 1000000000))
    variant = tag % 3
    dur = rnd(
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
    ceiling = (
        rng.choice([0.89, 0.895, 0.887, 0.899, 0.88])
        if not shift
        else rnd(0.875, 0.8998)
    )
    shape = rnd(0.72, 1.95) if not shift else rnd(0.62, 2.05)
    late = rnd(8.01, 10.8)
    extra = rnd(0.1, 0.43)

    def fraction(seconds):
        x = np.maximum(0, T) / seconds
        base = x**shape
        if shift and tag % 2 == 1:
            base = (1 - extra) * base + extra * np.log1p(2 * x) / np.log(3)
        elif shift or variant == 1:
            base = (1 - extra) * base + extra * (np.expm1(1.3 * x) / np.expm1(1.3))
        return 1 - 10 ** (-base)

    p = fraction(dur)
    post = (1 - p) * POST
    # Espectro relativo en log(R/G), log(B/G), log(G), escalado por 22.
    amp = rnd(0.42, 1.65)
    vector = amp * np.array([-1, rnd(-0.85, 0.37), rnd(0.94, 1.67)])
    direction = rnd(-0.32, 0.32, 2)
    weight = 1 + XY @ direction
    lag = C @ rnd(-0.48, 0.48, 2)
    lag -= lag.mean()
    if seed % 13 == 0:
        lag *= 0.06
    # Heterogeneidad espacial de amplitud y retraso, mantenida en todos los gemelos.
    lag += rnd(-0.075, 0.075, 13)
    lag -= lag.mean()
    # La iluminación en ángulo tiene una derivada individual que no se pasa al lector.
    # El primer eje actúa en la dirección del cambio cromático del tejido.
    angle = rnd(-np.pi, np.pi)
    axis = np.array([np.cos(angle), np.sin(angle)])
    swing = rnd(0.32, 1.22)
    gyro = rnd(0.018, 0.215) * np.sin(T * rnd(1.9, 5.8, (1, 2)) + rnd(0, 6.28, (1, 2)))
    gyro += POST * rnd(-0.14, 0.14, (1, 2)) * np.exp(-np.maximum(T, 0) / rnd(1, 5))
    # Los positivos también pueden tener un giro grande que se relaja.
    if (tag // 13) % 3 == 0:
        other = (1 - fraction(rnd(2.2, 8.7))) * POST
        gyro += other * swing * axis * rnd(-0.78, 1.15)
    if quiet:
        gyro *= rnd(0.006, 0.053)
    elif seed % 29 == 0:
        gyro[:, 1] *= 0.05
    position = gyro + rng.normal(0, 0.002 if not shift else 0.006, gyro.shape)
    if seed % 19 == 0:
        position[:] = np.nan
    # La parte angular puede curvarse en la prueba de transferencia.
    v = gyro @ axis / swing
    if shift or variant == 2:
        v += (0.23 if shift else 0.12) * v * v
    # Campo de luz compartido y variable con un componente local no explicado.
    theta = T * rnd(0.55, 3.8) + rnd(0, 6.28)
    delta = rnd(0.012, 0.143) * (1 + XY @ rnd(-0.55, 0.55, 2)) * np.sin(theta)
    gray = rnd(0.05, 0.48) * np.cos(0.65 * theta - 0.5 * XY[:, 0] + XY[:, 1])
    lighting = np.stack((delta, -0.51 * delta, gray), axis=2)
    curve = rnd(-0.035, 0.035) if not shift else rnd(-0.074, 0.074)
    lighting[:, :, 0] += curve * np.cos(1.27 * theta) * np.sum(XY**2, 1)
    if shift or seed % 5 == 0:
        spot = np.exp(
            -3.6 * ((XY[:, 0] - 0.38 * np.sin(theta)) ** 2 + (XY[:, 1] - 0.22) ** 2)
        )
        lighting += spot[:, :, None] * np.array([-0.065, 0.024, 0.083])
    noise = rnd(0.002, 0.023) if not shift else rnd(0.004, 0.032)
    base = lighting + rng.normal(size=lighting.shape) * noise
    base[:, :13] += ((v[:, None] * weight[:13])[:, :, None]) * vector
    texture = rng.normal(
        0, rnd(0.014, 0.129) if not shift else rnd(0.05, 0.18), (NT, 21)
    )
    texture += 0.02 * np.sin(theta) + 0.013 * (gyro @ axis)[:, None]
    # Componente común de textura correlacionada con los movimientos de la cámara.
    texture[:, :13] += rnd(-0.04, 0.04) * np.cos(theta * 0.61)
    if seed % 23 == 0:
        texture *= 0

    def center(y):
        return ((1 - y) * POST * (1 - lag * y) * weight[:13])[:, :, None] * vector

    bio = center(p)
    tangent = XY[:13] @ rnd(-0.65, 0.65, 2)
    light_spectrum = vector.copy()
    if tag % 4:
        light_spectrum[1:] += rnd(-0.16, 0.16, 2) * amp
    for case in CASES:
        z = base.copy()
        q = texture.copy()
        m = position.copy()
        actual = 0.0
        level = np.zeros(N)
        if case in ("llega", "detenida", "mixta", "pendiente"):
            y = p if case != "pendiente" else fraction(late)
            if case == "detenida":
                y = np.minimum(y, ceiling)
            if case == "mixta":
                stop = rnd(0.76, 0.888)
                b = 1 - (1 - y) ** rnd(0.70, 1.15)
                y = np.minimum(b, stop)
                z[:, :13] += bio - center(y)
                # Hacer que parte de la elevación sea luz aditiva local.
                q[:, :13] -= (bio - center(y))[:, :, 2]
            z[:, :13] += center(y)
            level = y[-N:, 0]
            if case == "llega":
                actual = dur
        elif case == "aditiva":
            # Mismo cambio de color. Un sumando luminoso ideal no multiplica la textura.
            z[:, :13] += bio
            q[:, :13] -= bio[:, :, 2]
        elif case == "extendida":
            z[:, :13] += bio
            z[:, 13:] += (post * weight[13:])[:, :, None] * vector
        elif case == "giro":
            z[:, :13] += bio
            # La variación angular explica el contraste en lugar de la recuperación.
            m += swing * post * axis
        else:
            assert case == "sombra"
            if seed % 7 != 0:
                # La sombra puede seguir la misma curva media. Cambian su centro y gradiente.
                bias = 0.0 if tag % 4 == 0 else rnd(0.14, 0.82)
                moving = 1 + bias * tangent * np.sin(theta)
                z[:, :13] += (post * weight[:13] * moving)[:, :, None] * light_spectrum
        yield case, actual, level, z, q, m


def pack(seed, shift=False):
    a = []
    b = []
    for kind, d, y, z, q, g in family(seed, shift):
        a.append(features(z, q, g))
        b.append(np.r_[float(kind == "llega"), d, y])
    a = np.stack(a)
    # El par giro comparte todos los datos ópticos. La aditiva cambia solo la textura.
    assert np.array_equal(a[0, :, :46], a[5, :, :46]) and np.array_equal(
        a[0, :, :40], a[3, :, :40]
    )
    return a, np.array(b, dtype="f")


def block(name):
    start, count = BLOCKS[name]
    with ProcessPoolExecutor(5) as pool:
        rows = list(
            pool.map(
                pack,
                range(start, start + count),
                [name == "adverso"] * count,
                chunksize=8,
            )
        )
    return [np.concatenate(it) for it in zip(*rows)]


def main():
    data = {}
    for name in ["entrena", "verifica"]:
        x, y = block(name)
        data[name + "_x"] = np.round(x, 3)  # Transporte solo para aprendizaje.
        data[name + "_label"] = y
        print(name, x.shape, y.shape, flush=True)
    (WORK / "nube").mkdir(exist_ok=True, parents=True)
    path = WORK / "nube/banco577.npz"
    np.savez_compressed(path, **data)
    rec = dict(
        input=sha256(path.read_bytes()).hexdigest(),
        seeds=BLOCKS,
        cases=CASES,
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        shapes={k: v.shape for k, v in data.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(rec, indent=2) + "\n")


if __name__ == "__main__":
    main()
