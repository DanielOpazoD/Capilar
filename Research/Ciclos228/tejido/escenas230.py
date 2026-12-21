"""Geometría conocida para evaluar seguimiento de material sobre texturas reales."""

import subprocess
import cv2 as cv
import numpy as np
from fuentes230 import GRID, ANCHORS, CENTER, RADIUS, WIDTH, HEIGHT

N = 6
CASES = [
    "giro",
    "sombra",
    "reflejo",
    "luz",
    "parcial",
    "oculto",
    "sustitucion",
    "ruido",
]
CONTROL = set(CASES[-3:])


def generate(seed):
    rng = np.random.default_rng(seed)
    angle = float(rng.uniform(0.08, 0.19) * rng.choice([-1, 1]))
    shift = rng.uniform([5, 3], [11, 7], 2) * rng.choice([-1, 1], 2)
    amp = float(rng.uniform(0.15, 0.29))
    for i in range(1, N + 1):
        u = i / N
        wave = np.sin(2 * np.pi * u)
        gain = np.sin(np.pi * u)
        theta = angle * gain
        m = np.array(
            [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]], "f"
        )

        def project(xy):
            d = (xy - CENTER) / RADIUS
            a, b = d[..., 0], d[..., 1]
            curvature = 0.28 * (np.sqrt(1 + 0.55 * a * a + 0.08 * b * b) - 1)
            elastic = np.exp(-0.8 * ((a - 0.15) ** 2 + (b + 0.12) ** 2)) * gain * amp
            x = a * (1 - 0.045 * gain) + curvature * wave + elastic * (a + 0.3 * b)
            y = b * (1 - 0.05 * wave) + elastic * (0.6 * b - 0.17 * a)
            return (
                CENTER
                + (np.stack([x, y], 2) @ m.T) * RADIUS
                + (shift * [u, wave]).astype("f")
            )

        forward = (project(GRID) - GRID).astype("f")
        inv = GRID.copy()
        for _ in range(9):
            inv = GRID - cv.remap(
                forward, inv, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
            )
        truth = project(ANCHORS[:, None, :])[:, 0].astype("f")
        check = cv.remap(inv, truth[:, None, :], None, cv.INTER_LINEAR)[:, 0]
        assert np.max(np.linalg.norm(check - ANCHORS, axis=1)) < 0.08
        yield inv, truth


def sequence(ref, other, seed):
    frames = []
    truth = []
    for i, (source, points) in enumerate(generate(seed), 1):
        u = i / N
        field = np.exp(-0.8 * np.square((source - CENTER) / RADIUS).sum(2))
        a = cv.remap(
            ref, source, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
        ).astype("f")
        a += field[..., None] * np.array([-3, 14, 1], "f") * (1 - u) ** 1.2
        p = (GRID - CENTER) / RADIUS - [4 * u - 2, 0.18]
        shade = 0.83 + 0.24 * np.tanh(0.92 * p[:, :, 0] + 0.38 * p[:, :, 1])
        shadow = (np.maximum(a, 0) / 255) ** 2.2 * shade[..., None]
        spot = np.exp(-1.6 * p[:, :, 0] ** 2 - 2.8 * p[:, :, 1] ** 2)
        shine = spot[..., None] * [0.42, 0.51, 0.60]
        cast = 255 * shadow ** (1 / 2.2)
        glow = 255 * (shadow + shine) ** (1 / 2.2)
        still = 255 * ((ref / 255.0) ** 2.2 * shade[..., None] + shine) ** (1 / 2.2)
        delta = (GRID - points[0]) / RADIUS
        partial = np.where((delta[:, :, 0] > 0.62)[..., None], [189, 123, 64], a)
        hidden = np.where(
            (np.linalg.norm(delta, axis=2) < 1.7)[..., None], [163, 97, 56], a
        )
        alt = cv.remap(
            other, source, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
        )
        frames.append(
            np.stack([a, cast, glow, still, partial, hidden, alt, noise(seed, i)])
        )
        truth.append(points)
    arr = np.array(frames).transpose(1, 0, 2, 3, 4)
    initial = np.stack([ref] * (len(CASES) - 1) + [noise(seed, 0)])
    output = np.concatenate([initial[:, None], arr], 1)
    return np.clip(np.rint(output), 0, 255).astype("u1"), np.array(truth)


def noise(seed, i):
    rng = np.random.default_rng(100 * seed + i)
    field = np.sin(0.045 * GRID[:, :, 1]) * 15
    return (
        np.array([105, 130, 180])
        + field[..., None]
        + rng.normal(0, 1.8, (HEIGHT, WIDTH, 3))
    )


def recode(frames):
    assert frames.shape[1:] == (N + 1, HEIGHT, WIDTH, 3) or frames.shape[1:] == (
        N + 1,
        2 * HEIGHT,
        2 * WIDTH,
        3,
    )
    flags = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
    ]
    p = subprocess.run(
        flags
        + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            f"{frames.shape[3]}x{frames.shape[2]}",
            "-r",
            "30",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "30",
            "-preset",
            "veryfast",
            "-x264-params",
            f"keyint={N + 1}:min-keyint={N + 1}:scenecut=0:open-gop=0:bframes=0:rc-lookahead=0",
            "-f",
            "h264",
            "-",
        ],
        input=frames.tobytes(),
        capture_output=True,
        check=True,
    )
    q = subprocess.run(
        flags
        + [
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
        ],
        input=p.stdout,
        capture_output=True,
        check=True,
    )
    return np.frombuffer(q.stdout, dtype="u1").reshape(frames.shape)


def highres(reference, other, seed):
    """Proyectar sobre el recorte del video con diámetro 128 antes de comprimir."""

    def sample(a):
        return cv.resize(a, (WIDTH, HEIGHT), interpolation=cv.INTER_AREA)

    low = sample(reference)
    alt = sample(other)
    # Exposición equivalente a la de las series canónicas, remuestreada en alta.
    seq, t = sequence(low, alt, seed)
    records = []
    shape = (2 * WIDTH, 2 * HEIGHT)
    grid = (
        np.indices((2 * HEIGHT, 2 * WIDTH), dtype="f")[::-1].transpose(1, 2, 0) + 0.5
    ) / 2 - 0.5
    for i, (source, points) in enumerate(generate(seed), 1):
        u = i / N
        warp = (cv.resize(source, shape, interpolation=cv.INTER_LINEAR) + 0.5) * 2 - 0.5
        f = cv.remap(
            reference, warp, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
        ).astype("f")
        field = np.exp(
            -0.8 * np.square(((warp + 0.5) / 2 - 0.5 - CENTER) / RADIUS).sum(2)
        )
        f += field[..., None] * np.array([-3, 14, 1], "f") * (1 - u) ** 1.2
        p = (grid - CENTER) / RADIUS - [4 * u - 2, 0.18]
        shade = 0.83 + 0.24 * np.tanh(0.92 * p[:, :, 0] + 0.38 * p[:, :, 1])
        shadow = (np.maximum(f, 0) / 255) ** 2.2 * shade[..., None]
        spot = np.exp(-1.6 * p[:, :, 0] ** 2 - 2.8 * p[:, :, 1] ** 2)
        shine = spot[..., None] * [0.42, 0.51, 0.60]
        cast = 255 * shadow ** (1 / 2.2)
        glow = 255 * (shadow + shine) ** (1 / 2.2)
        still = 255 * ((reference / 255.0) ** 2.2 * shade[..., None] + shine) ** (
            1 / 2.2
        )
        delta = (grid - points[0]) / RADIUS
        partial = np.where((delta[:, :, 0] > 0.62)[..., None], [189, 123, 64], f)
        hidden = np.where(
            (np.linalg.norm(delta, axis=2) < 1.7)[..., None], [163, 97, 56], f
        )
        alternate = cv.remap(
            other, warp, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101
        )
        records.append(
            np.stack(
                [
                    f,
                    cast,
                    glow,
                    still,
                    partial,
                    hidden,
                    alternate,
                    cv.resize(seq[-1, i], shape),
                ]
            )
        )
    initial = np.stack([reference] * (len(CASES) - 1) + [cv.resize(seq[-1, 0], shape)])
    out = np.concatenate([initial[:, None], np.stack(records, 1)], 1)
    high = np.clip(np.rint(out), 0, 255).astype("u1")

    def down(x):
        return np.stack([np.stack(list(map(sample, row))) for row in x])

    raw = down(high)
    return dict(base=raw, comprimido=recode(raw), previo=down(recode(high))), t
