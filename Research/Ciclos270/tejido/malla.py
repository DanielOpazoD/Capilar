"""Registro a una superficie con profundidad relativa y relajación local."""

import cv2 as cv
import numpy as np

cv.setNumThreads(1)


def relief(image):
    h = image.astype("f")
    z = h - cv.GaussianBlur(h, (0, 0), 2.1)
    return z / np.sqrt(cv.blur(z * z, (13, 13)) + 9)


def sample(image, xy):
    return cv.remap(
        image,
        xy[:, 0].reshape(-1, 1),
        xy[:, 1].reshape(-1, 1),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_CONSTANT,
    )[:, 0]


def readable(x):
    x = x - x.mean()
    return x / np.sqrt(0.003 + np.mean(x * x))


def basis(uv):
    # Aproximación ortográfica de una cúpula y un tramo de cilindro.
    u, v = uv.T
    h = np.sqrt(np.maximum(0.01, 0.5**2 - u * u - np.minimum(v, 0) ** 2)) - 0.5
    local = np.exp(-(u**2 + v**2) / 0.52)
    return np.column_stack([np.ones_like(u), u, v, h, u * local, v * local]).astype("f")


def correlation(x, y):
    return float(np.mean(readable(x) * readable(y)))


class Surface:
    def __init__(self, first, center, axis):
        self.d = float(np.linalg.norm(axis))
        if self.d < 24:
            raise ValueError("Tamaño insuficiente")
        self.center = np.asarray(center, dtype="f")
        self.basis = np.array([[axis[1], -axis[0]], axis], "f")
        first = relief(first)
        r = round(0.335 * self.d)
        self.maps = []
        for angle in (0, -10, 10):
            rot = cv.getRotationMatrix2D((0, 0), angle, 1)[:, :2].astype("f")
            transform = np.column_stack([rot.T, self.center - rot.T @ np.array([r, r])])
            ref = cv.warpAffine(
                first,
                transform,
                (2 * r + 1,) * 2,
                flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
            )
            self.maps.append((ref, rot))
        self.radius = r
        y, x = np.mgrid[-17:42, -19:20].astype("f") / 54
        take = x * x + np.minimum(y, 0) ** 2 < 0.345**2
        uv = np.column_stack([x[take], y[take]])
        self.design = basis(uv)
        # Dos bandas no usadas por Gauss–Newton, una en la punta y otra en la falange.
        self.tip = (uv[:, 1] > -0.12) & (uv[:, 1] < 0.08)
        self.shaft = (uv[:, 1] > 0.47) & (uv[:, 1] < 0.67)
        self.fit = ~(self.tip | self.shaft)
        self.ref = sample(first, self.center + uv @ self.basis)
        self.tuned = [
            readable(self.ref[self.fit]),
            readable(self.ref[self.tip]),
            readable(self.ref[self.shaft]),
        ]

    def start(self, v):
        scores = []
        for ref, rot in self.maps:
            m = cv.matchTemplate(v, ref, cv.TM_CCORR_NORMED)
            _, best, _, pt = cv.minMaxLoc(m)
            scores.append((best, pt, rot))
        value, xy, rot = max(scores, key=lambda t: t[0])
        if value < 0.24:
            return None
        p = np.zeros((6, 2), "f")
        p[0] = np.asarray(xy) + self.radius
        p[1:3] = self.basis @ rot.T
        return p

    def refine(self, source, initial, n, steps):
        d = self.design[self.fit, :n].copy()
        ref = self.tuned[0]
        p = initial[:n].copy()
        # Penalizar las desviaciones con más grados de libertad.
        ridge = np.array([0.8, 0.22, 0.1, 0.019, 0.055, 0.038], "f")[:n]
        diag = np.diag(np.tile(ridge, 2))
        for j in range(steps):
            z = sample(source, d @ p)
            a = z[:, 0] - np.mean(z[:, 0])
            scale = np.sqrt(0.003 + np.mean(a * a))
            residual = ref - a / scale
            jac = np.column_stack([d * z[:, 1:2], d * z[:, 2:3]]) / scale
            w = 1 / np.sqrt(1 + (residual / 0.85) ** 2)
            jw = jac.T * w
            h = jw @ jac + diag * (1.7 if j < 2 else 1)
            reg = (p - initial[:n]).T.ravel() * np.tile(ridge, 2)
            step = np.linalg.solve(h, jw @ residual - reg).reshape(2, n).T
            p += 0.74 * step
            if np.linalg.norm(step) < 0.029:
                break
        return p

    def inspect(self, v, p):
        z = sample(v, self.design[:, : len(p)] @ p)
        a = correlation(self.ref[self.tip], z[self.tip])
        b = correlation(self.ref[self.shaft], z[self.shaft])
        c = correlation(self.ref[self.fit], z[self.fit])
        check = np.array([[0, 0], [0.25, 0], [0, 0.25], [0, 0.65], [-0.25, 0]], "f")
        at = basis(check)[:, : len(p)]
        dx = (basis(check + [0.01, 0])[:, : len(p)] - at) @ p / (0.01 * self.d)
        dy = (basis(check + [0, 0.01])[:, : len(p)] - at) @ p / (0.01 * self.d)
        area = dx[:, 0] * dy[:, 1] - dx[:, 1] * dy[:, 0]
        return np.array(
            [
                a,
                b,
                c,
                area.min(),
                area.max(),
                np.max(abs(p[3])) / self.d if len(p) > 3 else 0,
            ]
        )

    def track(self, gray):
        v = relief(gray)
        p = self.start(v)
        if p is None:
            return [None, None]
        x = cv.Sobel(v, cv.CV_32F, 1, 0, ksize=3, scale=0.125)
        y = cv.Sobel(v, cv.CV_32F, 0, 1, ksize=3, scale=0.125)
        src = cv.merge((v, x, y))
        affine = self.refine(src, p, 3, 10)
        initial = p.copy()
        initial[:3] = affine
        curved = self.refine(src, initial, 6, 10)
        return [(m, self.inspect(v, m)) for m in [affine, curved]]

    def project(self, uv, model):
        return basis(uv)[:, : len(model)] @ model
