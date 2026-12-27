"""Mapa de tejido. Imágenes BGR, coordenadas nativas xy, salida en log verde."""

from dataclasses import dataclass

import cv2 as cv
import numpy as np

UNIT = 22.0
ORIGIN = np.array([72, 65], "f")
PIX = np.indices((205, 144))[::-1].transpose(1, 2, 0).astype("f")
phase = np.arange(8) * np.pi / 4
ring = np.stack((np.cos(phase), np.sin(phase)), 1)
RING = np.vstack((np.zeros((1, 2)), 0.52 * ring[::2], ring)).astype("f")


def mesh(xs, ys):
    return np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2).astype("f")


GRID = mesh(np.linspace(-0.7, 0.7, 5), np.linspace(-0.7, 0.7, 5))
NEAR = mesh(np.linspace(-0.78, 0.78, 5), [1.95, 2.25, 2.55])
FAR = NEAR + [0, 2.12]
WITNESS = mesh(np.linspace(-1.3, 1.3, 9), np.linspace(-1.3, 1.3, 9))
WITNESS = WITNESS[np.linalg.norm(WITNESS, axis=1) < 1.45]
UV = np.vstack([RING, GRID, NEAR, FAR, WITNESS]).astype("f")
GROUPS = {
    "trece": slice(0, 13),
    "mapa": slice(13, 38),
    "cerca": slice(38, 53),
    "lejos": slice(53, 68),
}
N = 68
POINTS = ORIGIN + UNIT * UV
OFFSETS = mesh(np.arange(-6, 7), np.arange(-6, 7))


def samples(img, points):
    p = points[:, None] + OFFSETS
    sig = cv.remap(img, p.astype("f"), None, cv.INTER_LINEAR).astype("f")
    z = sig - sig.mean(1, keepdims=True)
    return z / np.maximum(1e-5, np.linalg.norm(z, axis=1, keepdims=True))


def texture(image):
    # El rojo recortado no debe tapar el relieve en verde y azul.
    grey = 0.6 * image[..., 1].astype("f") + 0.4 * image[..., 0]
    x = cv.GaussianBlur(grey, (5, 5), 0.8)
    band = x - cv.GaussianBlur(x, (0, 0), 2.25)
    rms = np.sqrt(np.maximum(cv.blur(band**2, (15, 15)), 0))
    return np.clip(128 + 60 * band / (rms + 2), 0, 255).astype("u1"), rms


def basis(uv):
    r2 = (uv**2).sum(1)
    return np.column_stack(
        [np.ones(len(uv)), uv, np.exp(-0.8 * r2)[:, None] * uv, 0.25 * uv[:, 0] ** 2]
    )


def predict(d, weights):
    a = basis(UV[N:])
    w = weights[N:]
    p = np.zeros((6, 2))
    for c in [5.0, 2.2, 1.45, 0.9]:
        h = a.T * w
        p = np.linalg.solve(
            h @ a + np.diag([0.001, 0.2, 0.2, 0.9, 0.9, 1.0]), h @ d[N:]
        )
        residual = np.linalg.norm(d[N:] - a @ p, axis=1)
        w = weights[N:] / (1 + (residual / c) ** 2)
    return basis(UV) @ p


@dataclass
class Sample:
    xy: np.ndarray
    valid: np.ndarray
    quality: np.ndarray
    green: np.ndarray
    red_clipped: np.ndarray
    blue: np.ndarray

    def summary(self, key):
        sub = GROUPS[key]
        values = self.green[sub][self.valid[sub]]
        return (
            float(np.median(values))
            if len(values) > len(self.green[sub]) // 2
            else None
        )

    def signal(self, key):
        """Elección local, sin trayectorias futuras ni estado de cámara conocido."""
        group = GROUPS[key]
        mask = self.valid[group]
        g = self.green[group][mask]
        b = self.blue[group][mask]
        if not len(g):
            return None, None
        far = self.summary("lejos")
        if not np.isfinite(b).all():
            return None, None
        median = float(np.median(b))
        spread = float(np.quantile(b, 0.85) - np.quantile(b, 0.15))
        # Si el azul se mueve junto con el testigo lejano, comparar con él.
        # Con brillo no uniforme ambos pueden dejar de ser intercambiables.
        if spread < 0.050:
            if abs(median) < 0.024 and (far is None or abs(far) < 0.021):
                return "directa", g
            if far is not None and abs(median - 0.75 * far) < 0.040:
                return "lejos", g - far
        return "azul", g - b


class Map241:
    """El vector eje va desde el centro hacia la falange y mide un radio de análisis."""

    def __init__(self, reference, center, axis):
        self.center = np.array(center, "f")
        axis = np.asarray(axis, "f")
        if (
            self.center.shape != (2,)
            or axis.shape != (2,)
            or not np.isfinite([self.center, axis]).all()
        ):
            raise ValueError("Se requieren dos coordenadas finitas por vector.")
        self.radius = float(np.linalg.norm(axis))
        if self.radius < 10:
            raise ValueError("Radio insuficiente")
        self.rot = np.array([[axis[1], -axis[0]], axis], "f")
        self.xy = self.center + UV[:N] @ self.rot
        self.remap = self.center + ((PIX - ORIGIN) / UNIT) @ self.rot
        self.shape = reference.shape
        self.field, self.strength = texture(self.crop(reference))
        self.template = samples(self.field, POINTS)
        # Medir el verde en la imagen original, antes de normalizar la geometría.
        delta = mesh(np.linspace(-0.122, 0.122, 7), np.linspace(-0.122, 0.122, 7))
        self.offsets = delta[np.linalg.norm(delta, axis=1) <= 0.123] @ self.rot
        self.rest, self.ok, _, self.blue_ref = self.measure(reference, self.xy)

    def crop(self, image):
        if (
            image.shape != self.shape
            or image.ndim != 3
            or image.shape[-1] != 3
            or image.dtype != np.uint8
        ):
            raise ValueError("Se esperan imágenes BGR de 8 bits con el mismo tamaño.")
        return cv.remap(
            image, self.remap, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )

    def measure(self, frame, xy):
        p = xy[:, None] + self.offsets
        vals = cv.remap(frame, p.astype("f"), None, cv.INTER_LINEAR)
        median = np.median(vals, axis=1)
        green = vals[:, :, 1]
        ok = ((green > 3) & (green < 253)).mean(axis=1) > 0.85
        return (
            2.2 * np.log(np.maximum(median[:, 1], 1.0) / 255),
            ok,
            median[:, 2] >= 254,
            np.where(
                (median[:, 0] > 3) & (median[:, 0] < 253),
                2.2 * np.log(np.maximum(median[:, 0], 1.0) / 255),
                np.nan,
            ),
        )

    def read(self, image):
        current, _ = texture(self.crop(image))
        opts = {
            "winSize": (19, 19),
            "maxLevel": 2,
            "minEigThreshold": 0.0001,
            "criteria": (cv.TERM_CRITERIA_COUNT | cv.TERM_CRITERIA_EPS, 22, 0.025),
        }
        q, s, _ = cv.calcOpticalFlowPyrLK(self.field, current, POINTS, None, **opts)
        back, s2, _ = cv.calcOpticalFlowPyrLK(current, self.field, q, None, **opts)
        cycle = np.linalg.norm(back - POINTS, axis=1)
        shift = q - POINTS
        corr = (self.template * samples(current, q)).sum(1)
        strength = cv.remap(self.strength, POINTS[:, None], None, cv.INTER_LINEAR)[:, 0]
        ok = (
            (s[:, 0] * s2[:, 0] > 0)
            & (cycle < 1.5)
            & (corr > 0.45)
            & (strength > 0.45)
            & (np.linalg.norm(shift, axis=1) < 1.55 * UNIT)
        )
        weight = ok * corr**2 / (1 + (cycle / 0.9) ** 2)
        estimate = predict(shift, weight)
        distance = np.linalg.norm(shift - estimate, axis=1)
        support = ok[N:] & (distance[N:] < 1.55)
        stable = (
            support.sum() >= 15
            and np.median(corr[N:][support]) > 0.65
            and np.linalg.eigvalsh(np.cov(WITNESS[support].T)).min() > 0.10
        )
        # Los testigos se registran por su propio flujo. Evitar extrapolar la
        # deformación local del pulpejo hasta la base del dedo.
        for group in [GROUPS["cerca"], GROUPS["lejos"]]:
            valid = ok[group]
            if valid.sum() < 4:
                ok[group] = False
                continue
            distance[group] = (
                np.linalg.norm(shift[group] - np.median(shift[group][valid], 0), axis=1)
                * 0.45
            )
        xy = self.center + ((q[:N] - ORIGIN) / UNIT) @ self.rot
        qscore = np.clip(corr[:N], 0, 1) / (
            1 + 0.25 * (cycle[:N] ** 2 + distance[:N] ** 2)
        )
        green, visible, red, blue = self.measure(image, xy)
        use = (
            ok[:N]
            & (corr[:N] > 0.57)
            & (distance[:N] < 2.0)
            & (cycle[:N] < 1.21)
            & visible
            & self.ok
            & stable
        )
        # Ante una oclusión lateral, pocos puntos consistentes pueden
        # sobrevivir en un solo lado. No presentarlos como una lectura de zona.
        for group in GROUPS.values():
            if use[group].sum() <= len(use[group]) // 2:
                use[group] = False
        return Sample(xy, use, qscore, green - self.rest, red, blue - self.blue_ref)
