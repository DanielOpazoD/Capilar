"""Candidatos anatómicos antes y después de la oclusión, sin estimaciones de color final."""

from dataclasses import dataclass

import cv2 as cv
import numpy as np


@dataclass(frozen=True)
class Finger:
    center: np.ndarray
    direction: np.ndarray
    radius: float

    def project(self, uv):
        dy = self.direction
        dx = np.array([dy[1], -dy[0]])
        return (
            self.center + self.radius * (np.asarray(uv) @ np.stack([dx, dy]))
        ).astype("f")


def candidates(image):
    # Solo recibe una imagen. La silueta se compara con el fondo del borde superior.
    im = cv.GaussianBlur(image.astype("f"), (7, 7), 1.5)
    bg = np.median(im[:15].reshape(-1, 3), axis=0)
    diff = np.linalg.norm(im - bg, axis=2)
    # Distancia cromática y luminosa, sin prefijar el tono de piel.
    u = np.clip(diff, 0, 255).astype("uint8")
    val, _ = cv.threshold(u, 0, 255, cv.THRESH_OTSU)
    mask = (diff > max(12, 0.90 * val)).astype("uint8")
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, np.ones((5, 5), "uint8"))
    dist = cv.distanceTransform(mask, cv.DIST_L2, 5)
    # Encontrar el casquete distal de cada cresta, antes de cualquier selección por contacto.
    yy, xx = np.indices(mask.shape)
    score = dist - yy * 0.22
    peaks = (
        (score >= cv.dilate(score, np.ones((23, 19), "uint8")) - 1e-4)
        & (dist >= 10)
        & (dist <= 34)
        & (yy < 177)
        & (yy >= 23)
        & (xx > 5)
        & (xx < 138)
    )
    pts = []
    ys, xs = np.where(peaks)
    for i in np.argsort(ys):
        y, x = ys[i], xs[i]
        r = float(dist[y, x])
        if any(
            abs(p.center[0] - x) < 1.28 * r and y - p.center[1] < 3 * r for p in pts
        ):
            continue
        follow = []
        for step in [0.65, 1.15, 1.7, 2.15]:
            yi = int(y + step * r)
            if yi >= len(mask):
                continue
            lo = max(0, int(x - 0.94 * r))
            hi = min(mask.shape[1], int(x + 0.94 * r) + 1)
            j = lo + np.argmax(dist[yi, lo:hi])
            if dist[yi, j] > 0.60 * r:
                follow.append((j - x) / (yi - y))
        if len(follow) < 3:
            continue
        v = np.array([np.median(follow), 1.0])
        v /= np.linalg.norm(v)
        pts.append(Finger(np.array([x, y], dtype="f") + 0.07 * r * v, v, r))
    return pts


def choose_contact(fingers, rest, hold):
    """Asociar el tejido de reposo con la punta de la región que lo cubre."""
    if not fingers:
        return None
    d = np.linalg.norm(cv.GaussianBlur(hold - rest, (7, 7), 1.5), axis=-1)
    edge = np.maximum(14, 0.22 * np.quantile(d, 0.992))
    active = (d > edge).astype("uint8")
    n, regions, stats, _ = cv.connectedComponentsWithStats(active)
    if n < 2:
        return None
    k = 1 + np.argmax(stats[1:, cv.CC_STAT_AREA])
    ys, xs = np.where(regions == k)
    if len(xs) < 220:
        return None
    a, b = np.quantile(xs, [0.02, 0.98])
    side = 1 if a < 143 - b else -1
    tip = a if side < 0 else b
    band = abs(xs - tip) < 14
    y = float(np.median(ys[band]))

    def cost(p):
        expected = [tip - side * 0.97 * p.radius, y]
        return np.linalg.norm(expected - p.center) / p.radius

    ranked = sorted(fingers, key=cost)
    if cost(ranked[0]) > 1.42:
        return None
    if len(ranked) > 1 and cost(ranked[1]) - cost(ranked[0]) < 0.27:
        return None
    return ranked[0]


def previous(rest, hold):
    return choose_contact(candidates(rest), rest, hold)


def associate(pre, frame):
    options = candidates(frame)
    if not options:
        return None

    def cost(p):
        return (
            np.linalg.norm(p.center - pre.center) / pre.radius
            + abs(np.log(p.radius / pre.radius))
            + 0.6 * np.linalg.norm(p.direction - pre.direction)
        )

    p = sorted(options, key=cost)
    if cost(p[0]) > 1.3 or (len(p) > 1 and cost(p[1]) - cost(p[0]) < 0.20):
        return None
    return p[0]


def reference_points(finger):
    # Dos bordes de la falange, tres columnas interiores y la curva distal.
    shaft = [
        (x, y)
        for x in (-0.92, -0.58, 0, 0.58, 0.92)
        for y in (0.85, 1.25, 1.7, 2.2, 2.65)
    ]
    arc = [(0.91 * np.cos(t), -0.91 * np.sin(t)) for t in np.linspace(0, np.pi, 11)]
    return finger.project(shaft + arc)


def atlas(finger):
    from atlas80 import locations
    from textura71 import SCALE

    angle = np.arange(8) * np.pi / 4
    ring = np.stack([np.cos(angle), np.sin(angle)], axis=1)
    basis = np.vstack([np.zeros((1, 2)), 0.78 * ring[::2], 1.49 * ring])
    pts = (finger.project(0.345 * basis) + 0.5) / SCALE - 0.5
    return locations({"origin": pts[0], "xy": np.broadcast_to(pts, (52, 13, 2))})[0]
