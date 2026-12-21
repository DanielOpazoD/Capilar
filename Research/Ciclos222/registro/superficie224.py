"""Registro de superficie 2,5D. Recibe imágenes BGR y anclas de la primera imagen."""

import cv2 as cv
import numpy as np

METHODS = ("traslacion", "afin", "curva", "elastica")


def texture(a, mode="relieve"):
    # Evitar que la propia recuperación del verde cree correspondencias.
    r = a[:, :, 2].astype("f")
    b = a[:, :, 0].astype("f")
    v = {"relieve": 0.72 * r + 0.28 * b, "croma": r - b}[mode]
    grey = cv.GaussianBlur(v, (3, 3), 0.62)
    relief = grey - cv.GaussianBlur(grey, (0, 0), 2.2)
    return np.clip(128 + 6 * relief, 0, 255).astype("u1")


def basis(u):
    # Coordenadas materiales inferidas desde los primeros 13 puntos. La profundidad
    # relativa es cuadrática. La última pareja modela una relajación local.
    q = (u * u).sum(1)
    local = u * np.exp(-0.95 * q)[:, None]
    return np.column_stack([np.ones(len(u)), u, 0.25 * q, local])


def regress(u, d, weights, query, model):
    if model == "traslacion":
        return np.repeat(np.median(d, 0)[None], len(query), 0)
    n = {"afin": 3, "curva": 4, "elastica": 6}[model]
    m = basis(u)[:, :n]
    ridge = np.diag([1e-6, 0.35, 0.35, 0.26, 0.84, 0.84][:n])
    w = weights.copy()
    for _ in range(4):
        mt = m.T * w
        p = np.linalg.solve(mt @ m + ridge, mt @ d)
        err = np.linalg.norm(m @ p - d, axis=1)
        w = weights / (1 + (err / 0.85) ** 2)
    return basis(query)[:, :n] @ p


def similarity(a, b, p, q):
    offset = (
        np.stack(np.meshgrid(np.arange(-4, 5), np.arange(-4, 5)), 2)
        .reshape(-1, 2)
        .astype("f")
    )

    def sample(img, xy):
        patch = cv.remap(
            img, xy[:, None, :] + offset[None, :, :], None, cv.INTER_LINEAR
        ).astype("f")
        centered = patch - patch.mean(1, keepdims=True)
        return centered / (np.linalg.norm(centered, axis=1, keepdims=True) + 1.0e-6)

    return (sample(a, p) * sample(b, q)).sum(1)


def cloud(origin, r):
    u, v = np.meshgrid(np.arange(-7, 8), np.arange(-7, 8))
    disk = np.column_stack((u.ravel(), v.ravel())) / 4
    return (origin + r * disk[np.linalg.norm(disk, axis=1) < 1.55]).astype("f")


class Reader:
    """Cada cierre se registra directamente con el ancla, sin acumular el flujo."""

    def __init__(self, image, anchors, mode="relieve"):
        self.reference = texture(image, mode)
        self.mode = mode
        self.points = np.asarray(anchors, "f")
        if self.points.shape != (13, 2) or not np.isfinite(self.points).all():
            raise ValueError("Se necesitan trece anclas finitas.")
        self.center = self.points[0]
        self.radius = float(
            np.median(np.linalg.norm(self.points[5:] - self.center, axis=1))
        )
        if self.radius < 6:
            raise ValueError("Anclas insuficientemente separadas.")
        self.p = cloud(self.center, self.radius)

    def measure(self, image):
        a = self.reference
        b = texture(image, self.mode)
        p = self.p
        flow = dict(
            winSize=(11, 11),
            maxLevel=2,
            criteria=(cv.TERM_CRITERIA_COUNT | cv.TERM_CRITERIA_EPS, 16, 0.025),
            minEigThreshold=0.0001,
        )
        q, status1, err = cv.calcOpticalFlowPyrLK(a, b, p, None, **flow)
        back, status2, _ = cv.calcOpticalFlowPyrLK(b, a, q, None, **flow)
        gap = np.linalg.norm(back - p, axis=1)
        displacement = q - p
        uv = (p - self.center) / self.radius
        use = (
            (status1[:, 0] > 0)
            & (status2[:, 0] > 0)
            & (gap < 0.95)
            & (err[:, 0] < 18)
            & (np.linalg.norm(displacement, axis=1) < 1.6 * self.radius)
        )
        count = int(use.sum())
        if count < 18:
            return {}, "pocos puntos"
        agreement = similarity(a, b, p[use], q[use])
        if np.median(agreement) < 0.72:
            return {}, "parches dispares"
        u = uv[use]
        d = displacement[use]
        if np.count_nonzero(np.linalg.norm(u, axis=1) < 0.95) < 6:
            return {}, "centro sin soporte"
        if (
            np.linalg.eigvalsh(np.cov(u.T))[0] < 0.14
            or np.linalg.norm(u.mean(0)) > 0.68
        ):
            return {}, "concentración"
        confidence = 1 / (1 + (gap[use] / 0.5) ** 2 + (err[use, 0] / 11) ** 2)
        proposal = regress(u, d, confidence, u, "elastica")
        if np.median(np.linalg.norm(proposal - d, axis=1)) > 0.90:
            return {}, "incoherencia"
        query = (self.points - self.center) / self.radius
        outputs = {
            k: self.points + regress(u, d, confidence, query, k) for k in METHODS
        }
        return outputs, "ok"


def material(reader):
    # Energía local del relieve. Una luminancia casi plana con grano que el códec
    # repite puede producir flujo nulo perfectamente coherente sin tejido.
    signal = (reader.reference.astype("f") - 128) ** 2
    rms = np.sqrt(cv.blur(signal, (7, 7)))
    support = cv.remap(rms, reader.p[:, None, :], None, cv.INTER_LINEAR)
    return float(np.median(support))


class Tracker:
    def __init__(self, image, anchors):
        self.readers = [Reader(image, anchors, m) for m in ("relieve", "croma")]

        a, b = map(material, self.readers)
        self.support = a >= 4 or b >= 2

    def read(self, image):
        if not self.support:
            return {}, "referencia sin textura", "referencia sin textura"
        primary, reason = self.readers[0].measure(image)
        if primary:
            return primary, "relieve", reason
        spare, status = self.readers[1].measure(image)
        if spare:
            return spare, "croma", reason
        return {}, status, reason
