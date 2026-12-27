"""Registro local sin conocer la transformación aplicada ni el instante de lectura."""

import cv2 as cv
import numpy as np


def field(frame):
    # Separar la textura en dos bandas. Reducir dependencia de color absoluto.
    b, g, r = cv.split(frame.astype("f"))
    val = 0.3 * b + 0.25 * g + 0.45 * r
    fine = cv.GaussianBlur(val, (5, 5), 0.78)
    medium = cv.GaussianBlur(fine, (0, 0), 1.65)
    coarse = cv.GaussianBlur(medium, (0, 0), 3.6)
    signal = fine - medium + 0.36 * (medium - coarse)
    # Normalización local limitada en zonas muy lisas.
    scale = np.sqrt(cv.blur(signal * signal, (13, 13)) + 2.6**2)
    out = np.clip(128 + 60 * signal / scale, 0, 255).astype("u1")
    return out, fine, signal


def basis(u):
    a, b = u.T
    d = a * a + b * b
    # La deformación distal afecta menos a la falange que al centro.
    local = np.exp(-0.85 * d)
    return np.column_stack([np.ones(len(u)), a, b, a * a * 0.25, local * a, local * b])


def fit(u, d, w, n=6):
    a = basis(u)[:, :n]
    ridge = np.diag([1e-5, 0.7, 0.7, 0.8, 0.6, 0.6][:n])
    z = w.copy()
    for c in (3.0, 1.6, 0.95, 0.7):
        mt = a.T * z
        p = np.linalg.solve(mt @ a + ridge, mt @ d)
        err = np.linalg.norm(a @ p - d, axis=1)
        z = w / (1 + (err / c) ** 2)
    return p


def patch(img, points):
    offsets = np.indices((11, 11)).reshape(2, -1).T.astype("f") - 5
    m = cv.remap(
        img, points[:, None, :].astype("f") + offsets[None], None, cv.INTER_LINEAR
    ).astype("f")
    q = m - m.mean(1, keepdims=True)
    return q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-6)


def crease(light, center, r):
    # Buscar un surco transversal y rechazar zonas sobreimpresas o sin pigmento.
    x, y = np.rint(center).astype(int)
    x0 = max(0, x - round(1.35 * r))
    x1 = min(light.shape[1], x + round(1.35 * r))
    rows = np.arange(y + round(1.8 * r), min(y + round(5.8 * r), len(light) - 12))
    if len(rows) == 0:
        return None
    values = light[:, x0:x1]
    valley = (values[rows - 4] + values[rows + 4]) * 0.5 - values[rows]
    score = (
        np.median(valley, 1)
        - np.mean(abs(valley - np.median(valley, 1)[:, None]), 1) * 0.15
    )
    ok = (values[rows].min(1) > 42) & (values[rows].max(1) < 245)
    idx = np.argmax(np.where(ok, score, -np.inf))
    if not ok[idx] or score[idx] < 1.5:
        return None
    return int(rows[idx])


def align(a, b, pixels, uv, initial):
    # Afinar posición subpíxel sobre el gradiente desproyectado de la textura.
    cols = basis(uv)
    ref = a[pixels[:, 1], pixels[:, 0]].astype("f")
    im = b.astype("f")
    gx = cv.Sobel(im, cv.CV_32F, 1, 0, scale=0.125)
    gy = cv.Sobel(im, cv.CV_32F, 0, 1, scale=0.125)
    stacked = cv.merge((im, gx, gy))
    state = initial.copy()
    ridge = np.diag(np.repeat(np.array([1.2, 1.1, 1.1, 3.0, 1.0, 1.0]), 2))
    for _ in range(4):
        xy = (pixels + cols @ state).astype("f")
        k = cv.remap(stacked, xy[:, None, :], None, cv.INTER_LINEAR)[:, 0]
        residual = k[:, 0] - ref
        weights = 1 / (1 + (residual / 12) ** 2)
        jac = (cols[:, :, None] * k[:, None, 1:]).reshape(len(pixels), -1)
        h = jac.T * weights
        lhs = h @ jac + 3300 * ridge
        rhs = h @ residual + 3300 * ridge @ (state - initial).ravel()
        step = np.linalg.solve(lhs, rhs)
        state -= np.clip(step, -0.8, 0.8).reshape(-1, 2)
    return state


class Reader:
    """Trece anclas en coordenadas locales, eje longitudinal hacia abajo."""

    def __init__(self, image, anchors):
        self.targets = np.array(anchors, dtype="f")
        if self.targets.shape != (13, 2) or not np.isfinite(self.targets).all():
            raise ValueError("Se requieren trece puntos finitos.")
        self.center = self.targets[0]
        self.r = float(
            np.median(np.linalg.norm(self.targets[5:] - self.center, axis=1))
        )
        if self.r < 7:
            raise ValueError("Radio inicial insuficiente.")
        if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
            raise ValueError("Imagen BGR inválida.")
        if np.any(
            np.minimum(self.center, np.array(image.shape[1::-1]) - self.center)
            < self.r * 1.45 + 7
        ):
            raise ValueError("Anclas demasiado cercanas al borde.")
        self.image = image.copy()
        self.ref, self.light, signal = field(image)
        p = np.indices((13, 13)).reshape(2, -1).T.astype("f") / 4 - 1.5
        self.u = p[np.linalg.norm(p, axis=1) <= 1.4]
        self.crease = crease(self.light, self.center, self.r)
        self.witness = len(self.u)
        if self.crease is not None:
            pts = np.stack(
                np.meshgrid(np.linspace(-1.16, 1.16, 9), [-0.35, 0, 0.35]), 2
            ).reshape(-1, 2)
            pts[:, 1] += (self.crease - self.center[1]) / self.r
            self.u = np.vstack([self.u, pts])
        self.p = (self.u * self.r + self.center).astype("f")
        self.q = (self.targets - self.center) / self.r
        self.refpatch = patch(self.ref, self.p)
        a = cv.remap(
            cv.blur(signal**2, (7, 7)),
            self.p[: self.witness, None, :],
            None,
            cv.INTER_LINEAR,
        )
        self.strength = float(np.sqrt(np.median(a)))
        x0, y0 = np.rint(self.center).astype(int)
        offset = np.indices((39, 39)).reshape(2, -1).T - 19
        self.pixels = offset[np.linalg.norm(offset, axis=1) < 1.4 * self.r] + [x0, y0]
        self.uv = (self.pixels - self.center) / self.r
        self.landmarks = patch(self.ref, self.targets)

    def flow(self, target):
        flow = dict(
            winSize=(17, 17),
            maxLevel=2,
            criteria=(cv.TERM_CRITERIA_COUNT | cv.TERM_CRITERIA_EPS, 22, 0.025),
            minEigThreshold=0.0001,
        )
        p = self.p
        q, s, e = cv.calcOpticalFlowPyrLK(self.ref, target, p, None, **flow)
        rev, s2, _ = cv.calcOpticalFlowPyrLK(target, self.ref, q, None, **flow)
        gap = np.linalg.norm(rev - p, axis=1)
        strength = (self.refpatch * patch(target, q)).sum(1)
        ok = (
            (s[:, 0] > 0)
            & (s2[:, 0] > 0)
            & (gap < 1.35)
            & (strength > 0.35)
            & (np.linalg.norm(q - p, axis=1) < self.r * 2)
        )
        quality = (np.maximum(0, strength) ** 2) / (1 + (gap / 0.75) ** 2)
        return q - p, ok, quality, strength

    def read(self, frame, with_crease=True):
        if self.ref.shape != frame.shape[:2]:
            raise ValueError("Resolución inconsistente.")
        if self.strength < 0.67:
            return None, "textura"
        target, light, _ = field(frame)
        d, ok, w, corr = self.flow(target)
        core = np.arange(len(ok)) < self.witness
        if not with_crease:
            ok &= core
        if (ok & core).sum() < 20:
            return None, "pocos"
        # El pliegue informa el movimiento grueso. Nunca puede suplir la piel tapada.
        w[~core] *= 0.48
        initial = fit(self.u[ok], d[ok], w[ok])
        residual = np.linalg.norm(d - basis(self.u) @ initial, axis=1)
        use = ok & (residual < 1.4)
        local = use & core
        visible = local & (np.linalg.norm(self.u, axis=1) < 0.85)
        if local.sum() < 22 or visible.sum() < 6:
            return None, "centro"
        if np.median(corr[local]) < 0.74 or np.median(residual[local]) > 0.53:
            return None, "parecido"
        if np.linalg.eigvalsh(np.cov(self.u[local].T))[0] < 0.09:
            return None, "dispersión"
        p = fit(self.u[use], d[use], w[use])
        adjusted = align(self.ref, target, self.pixels, self.uv, p)
        pos = self.targets + basis(self.q) @ adjusted
        aligned = np.sum(patch(target, pos) * self.landmarks, 1)
        if np.median(aligned) < 0.64:
            return None, "bajo contraste"
        return pos, "ok"

    def visibility(self, frame, points):
        # Comparar la textura y la desviación de color local. La sombra global
        # y un cambio común de exposición se descuentan antes de rechazar.
        if points is None:
            return np.zeros(13, bool)

        def rgb(x, p):
            return cv.remap(
                cv.GaussianBlur(x.astype("f"), (3, 3), 0.7),
                p[:, None, :].astype("f"),
                None,
                cv.INTER_LINEAR,
            )[:, 0, :]

        delta = rgb(frame, points) - rgb(self.image, self.targets)
        delta -= np.median(delta, axis=0)
        direct = (patch(field(frame)[0], points) * self.landmarks).sum(1)
        # Excluir la vecindad de bordes cromáticos nuevos para no incorporar al operador.
        color = cv.GaussianBlur(frame.astype("f"), (3, 3), 0.7)
        kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7))
        edge = cv.dilate(color, kernel) - cv.erode(color, kernel)
        local = cv.remap(edge, points[:, None, :].astype("f"), None, cv.INTER_LINEAR)[
            :, 0, :
        ]
        return (direct > 0.55) & (np.abs(delta).max(1) < 34) & (local.max(1) < 48)

    def combine(self, frame, proposal, original):
        # 224 usa relieve y croma. Si solo ese lector encuentra el dedo exigir
        # contraste cromático o luminancia que apoye varias anclas centrales.
        if self.strength < 0.67:
            return None
        if original is not None:
            if proposal is not None:
                distance = np.linalg.norm(original - proposal, axis=1)
                if np.median(distance) > 1.15:
                    return None
                static = np.linalg.norm(original - self.targets, axis=1).mean() < 0.35
                proposal = original if static else 0.8 * proposal + 0.2 * original
            else:
                from superficie224 import texture

                high = np.maximum.reduce(
                    [
                        np.sum(
                            patch(texture(self.image, m), self.targets)
                            * patch(texture(frame, m), original),
                            1,
                        )
                        for m in ("relieve", "croma")
                    ]
                )
                if (high > 0.64).sum() < 7 or np.median(high[:5]) < 0.60:
                    return None
                proposal = original
        if proposal is None:
            return None
        return proposal

    def track(self, frame):
        from superficie224 import Tracker

        base = Tracker(self.image, self.targets).read(frame)[0].get("elastica")
        points = self.combine(frame, self.read(frame)[0], base)
        return points, self.visibility(frame, points)
