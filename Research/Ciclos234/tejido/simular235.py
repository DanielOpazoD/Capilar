"""Secuencias apareadas con anatomía fotográfica y trayectoria material conocida."""

import subprocess
from dataclasses import dataclass

import cv2 as cv
import numpy as np
from fuentes230 import ANCHORS, CENTER, GRID, RADIUS

# Serie dispersa para registro directo al reposo. El primer cuadro está cubierto.
TIMES = np.arange(0, 10, 0.25)
GAMMA = 2.2
LINEAR = (np.arange(256, dtype="f") / 255) ** GAMMA


def camera(x):
    return np.rint(255 * np.clip(x, 0, 1) ** (1 / GAMMA)).astype("u1")


def remaining(times, t90, shape, pause):
    def clock(t):
        return t - np.clip(t - 0.38 * t90, 0, pause * t90)

    return np.exp(-np.log(10) * (clock(times) / clock(t90)) ** shape)


def project(t, turn, offset, stretch, freq):
    """Deformación radial, giro de superficie curva y componente rígida en cámara."""
    a, b = ((GRID - CENTER) / RADIUS).transpose(2, 0, 1)
    phase = t * freq
    roll = np.sin(phase + 0.68) * turn
    scale = stretch * (0.84 * np.exp(-t / 1.2) + 0.16 * np.cos(phase))
    local = np.exp(-0.76 * ((a - 0.13) ** 2 + (b + 0.15) ** 2)) * scale
    bend = 0.26 * (np.sqrt(1 + 0.54 * a * a + 0.08 * b * b) - 1) * np.cos(phase)
    u = a * (1 - 0.035 * np.sin(phase)) + bend + local * (a + 0.2 * b)
    v = b * (1 - 0.026 * np.cos(phase)) + local * (0.55 * b - 0.16 * a)
    rot = np.array([[np.cos(roll), np.sin(roll)], [-np.sin(roll), np.cos(roll)]], "f")
    drift = offset * np.array([np.cos(0.84 * phase), np.sin(phase)], "f")
    direct = CENTER + np.stack((u, v), 2) @ rot * RADIUS + drift
    direct = direct.astype("f")
    displacement = direct - GRID
    inv = GRID.copy()
    for _ in range(9):
        inv = GRID - cv.remap(
            displacement, inv, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )
    target = cv.remap(direct, ANCHORS[:, None], None, cv.INTER_LINEAR)[:, 0]
    check = cv.remap(inv, target[:, None], None, cv.INTER_LINEAR)[:, 0]
    if np.linalg.norm(check - ANCHORS, axis=1).max() > 0.09:
        raise ArithmeticError("Inversión inestable")
    return inv, target


@dataclass(frozen=True)
class Sample:
    t: float
    xy: np.ndarray
    bgr: np.ndarray
    signal: float
    covered: bool


def pairs(reference, operator, index, seed):
    """Orden de los ejes de salida: detención y luz. No se entregan marcas al lector."""
    rng = np.random.default_rng(seed)
    limits = [(1.5, 3), (3, 6), (6, 8), (6, 8)]
    t90 = rng.uniform(*limits[index % 4])
    shape = rng.uniform(0.8, 1.55)
    pause = rng.uniform(0.05, 0.2) if index % 3 == 0 else 0.0
    floor = rng.uniform(0.104, 0.132)
    turn = rng.uniform(0.1, 0.225) * rng.choice([-1, 1])
    stretch = rng.uniform(0.15, 0.32)
    offset = (rng.uniform([4.0, 3.0], [9.0, 6.0]) * rng.choice([-1, 1], 2)).astype("f")
    freq = rng.uniform(0.65, 1.5)
    pigment = np.array(
        [rng.uniform(0.01, 0.06), rng.uniform(0.14, 0.24), rng.uniform(-0.04, 0.01)],
        "f",
    )
    gloss = rng.uniform(0.18, 0.43)
    tint = np.array([rng.uniform(0.8, 1.14), 1, rng.uniform(0.9, 1.2)], "f")
    axis = rng.uniform(0.8, 1.15)
    center = rng.uniform(-0.18, 0.18, size=2).astype("f")

    def footprint(xy):
        u = (xy - CENTER) / RADIUS - center
        return np.exp(-0.39 * ((u[..., 0] * axis) ** 2 + u[..., 1] ** 2) ** 2)

    amplitude = (pigment[1] - pigment[2]) * np.median(footprint(ANCHORS[:5]))
    glove = index // 4 % 2 == 0
    for t, d in zip(TIMES, remaining(TIMES, t90, shape, pause), strict=True):
        inv, pos = project(t, turn, offset, stretch, freq)
        image = cv.remap(
            LINEAR[reference],
            inv,
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )
        skin = footprint(inv)
        phase = freq * t
        x, y = ((GRID - pos[0]) / RADIUS).transpose(2, 0, 1)
        shade = (
            0.95
            + 0.18 * np.sin(phase)
            + 0.15 * np.tanh(0.82 * x + 0.32 * y - np.sin(phase))
        )
        wb = np.exp(
            0.018 * np.sin(phase * 0.63 + 0.35) * np.array([0.66, 0.27, -0.65], "f")
        )
        exposure = shade[..., None].astype("f") * wb
        spot = gloss * np.exp(
            -1.5 * (x - 1.25 * np.cos(phase)) ** 2
            - 2.2 * (y - 0.38 * np.sin(phase)) ** 2
        )
        shine = spot[..., None].astype("f") * tint
        # Igual ruido de cámara para los cuatro contrafactuales.
        noise = rng.normal(0, 0.0015, image.shape).astype("f")
        samples = []
        for value in (d, max(d, floor)):
            # Gradiente de velocidad periférico con un núcleo de tiempo común.
            radius = np.linalg.norm((inv - CENTER) / RADIUS, axis=2)
            rate = 1 + 0.24 * np.clip(radius - 0.58, 0, 1) * np.tanh(
                (inv[..., 1] - CENTER[1]) / RADIUS
            )
            local = skin * np.power(np.float32(value), rate)
            affected = image * np.exp(local[..., None].astype("f") * pigment)
            bare = exposure * affected + noise
            frames = camera(np.stack((bare, bare + shine)))
            if t < 0.5:
                occlusion = (x + 2.25 + 8.5 * t) ** 2 + (0.86 * y) ** 2 < 4.4**2
                layer = np.roll(operator, (2, -int(t * 8.5 * RADIUS)), axis=(0, 1))
                if glove:
                    layer = (
                        np.array([193, 148, 81])
                        * (1 + 0.10 * np.cos(x * 0.8 + y * 0.7))[..., None]
                    ).astype("u1")
                frames[:, occlusion] = layer[occlusion]
            samples.append(
                [
                    Sample(float(t), pos, frame, float(amplitude * value), t == 0)
                    for frame in frames
                ]
            )
        yield t90, glove, samples


def compress(stacks):
    """H.264 en memoria. QP fijo sin reordenar ni mirar el futuro entre ramas."""
    _n, steps, h, w, c = stacks.shape
    assert (h, w, c) == (144, 96, 3) and stacks.dtype == np.uint8
    common = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
    ]
    encode = [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{w}x{h}",
        "-r",
        "4",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        "-qp",
        "24",
        "-preset",
        "veryfast",
        "-x264-params",
        f"keyint={steps}:min-keyint={steps}:scenecut=0:open-gop=0:bframes=0:rc-lookahead=0:mbtree=0",
        "-f",
        "h264",
        "-",
    ]
    decode = [
        "-f",
        "h264",
        "-i",
        "-",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-",
    ]

    def pipe(commands, data):
        return subprocess.run(
            common + commands, input=data, capture_output=True, check=True
        ).stdout

    return np.frombuffer(
        pipe(decode, pipe(encode, stacks.tobytes())), np.uint8
    ).reshape(stacks.shape)
