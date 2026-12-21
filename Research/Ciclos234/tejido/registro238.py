"""Registro causal anclado al reposo y contraste con referencias externas."""

import cv2 as cv
import numpy as np
from seguir230 import Reader, align, basis, field
from superficie224 import Tracker


def linear(frame):
    # Aproximación de la transferencia de cámara, sin conocer el simulador.
    return cv.GaussianBlur((frame.astype("f") / 255) ** 2.15, (5, 5), 1.05)


def observe(img, points):
    return cv.remap(img, points[:, None, :].astype("f"), None, cv.INTER_LINEAR)[
        :, 0
    ].clip(0.003)


def ratios(before, after):
    delta = np.log(after / before)
    return delta[:, :2] - delta[:, 2, None]


def supported(pts, mask):
    return pts is not None and mask.sum() >= 6 and mask[:5].sum() >= 3


class Register:
    def __init__(self, rest, targets):
        self.base = Reader(rest, targets)
        self.fast = Tracker(rest, targets)
        self.rest = linear(rest)
        self.center = self.base.center
        self.r = self.base.r
        self.prior = []

        # Testigos proximales a ambos lados y sobre la falange.
        u = np.indices((17, 12))[::-1].reshape(2, -1).T.astype("f")
        self.outer = (u - [5.5, 5]) * 0.18
        self.outer[:, 1] += 1.12
        radius = np.linalg.norm(self.outer, axis=1)
        self.outer = self.outer[(radius > 1.78) & (radius < 2.68)]
        a = np.linspace(-0.68, 0.68, 11)
        inner = np.stack(np.meshgrid(a, a), 2).reshape(-1, 2)
        self.inner = inner[np.linalg.norm(inner, axis=1) < 0.65]
        self.refinner = observe(self.rest, self.center + self.inner * self.r)
        self.refouter = observe(self.rest, self.center + self.outer * self.r)
        self.refpoint = observe(self.rest, self.base.targets)
        self.pinv = np.linalg.pinv(basis(self.base.q))
        self.aff = np.linalg.pinv(np.column_stack((np.ones(8), self.base.q[5:])))

    def track(self, frame):
        r = self.base
        old = self.fast.read(frame)[0].get("elastica")
        proposal = r.combine(frame, r.read(frame)[0], old)
        mask = r.visibility(frame, proposal)
        return proposal, mask

    def refine(self, frame, pts, mask):
        r = self.base
        initial = None
        if pts is not None:
            initial = self.pinv @ (pts - r.targets)
        elif self.prior:
            initial = self.prior[-1].copy()
            if len(self.prior) >= 2:
                initial += 0.68 * (initial - self.prior[-2])
        if initial is None or r.strength < 0.67:
            self.prior.clear()
            return pts, mask
        target, _, _ = field(frame)
        state = align(r.ref, target, r.pixels, r.uv, initial)
        if pts is None:
            state = align(r.ref, target, r.pixels, r.uv, state)
        pos = r.targets + basis(r.q) @ state
        # Quitar el giro antes de comparar el relieve local. El brillo móvil
        # no debe decidir la alineación de toda la superficie.
        offset = np.indices((11, 11)).reshape(2, -1).T.astype("f") - 5
        orig = r.targets[:, None, :] + offset
        uv = (orig.reshape(-1, 2) - self.center) / self.r
        warped = orig + (basis(uv) @ state).reshape(orig.shape)
        value = cv.remap(target, warped.astype("f"), None, cv.INTER_LINEAR).astype("f")
        q = value - value.mean(axis=1, keepdims=True)
        corr = (r.landmarks * q).sum(1) / (np.linalg.norm(q, axis=1) + 1e-6)
        strong = corr > 0.52
        # Un desplazamiento imposible o sin confirmación limpia rompe la memoria.
        extent = np.linalg.norm(pos[5:] - pos[0], axis=1) / self.r
        safe = (
            strong.sum() >= 7
            and strong[:5].sum() >= 3
            and np.median(corr) > 0.58
            and extent.min() > 0.84
            and extent.max() < 1.22
            and np.linalg.norm(pos[0] - self.center) < 1.55 * self.r
        )
        if safe:
            # Regularizar la curvatura cuando el reflejo ha ocultado una zona.
            drift = state.copy()
            drift[3:] *= 0.3
            pos = r.targets + basis(r.q) @ drift
            self.prior = (self.prior + [state])[-2:]
            if supported(pts, mask):
                return pts, mask
            if (
                len(self.prior) >= 2
                and np.linalg.norm(pos - r.targets, axis=1).max() < 1.3 * self.r
            ):
                return pos, strong
            return pts, mask
        if pts is None:
            self.prior.clear()
        else:
            self.prior = [initial]
        return pts, mask

    def color(self, frame, pts, mask):
        if not supported(pts, mask):
            return None
        img = linear(frame)
        raw = ratios(self.refpoint, observe(img, pts))[:5, 1]
        p = self.pinv @ (pts - self.base.targets)
        xy = self.center + self.r * self.inner + basis(self.inner) @ p
        # Extender la transformación rígida periférica. Extrapolar la
        # compresión local movería el testigo hacia tejido no comparable.
        a = self.aff @ (pts[5:] - self.base.targets[5:])
        outer = self.center + self.r * self.outer + a[0] + self.outer @ a[1:]
        outside = observe(img, outer)
        background = ratios(self.refouter, outside)
        good = outside.max(axis=1) < 0.983
        drift = np.median(background[good], axis=0) if good.sum() >= 15 else np.zeros(2)
        observed = observe(img, xy)
        v = ratios(self.refinner, observed) - drift
        # Aproximar la intensidad de brillo con cambios azul/rojo, ajeno
        # al verde que aporta la mayor parte de la señal observada.
        blue = v[:, 0]
        unclipped = observed.max(axis=1) < 0.983
        selection = unclipped if unclipped.sum() >= 10 else np.ones(len(v), bool)
        cutoff = np.quantile(blue[selection], 0.22) + 0.013
        low = selection & (blue < cutoff)
        # Una parte del brillo también alcanza el verde. Se ignoran cambios
        # pequeños compatibles con pigmentación o deriva del blanco.
        estimates = v[low, 1] - 0.70 * np.maximum(v[low, 0] - 0.010, 0)
        return np.array([np.median(raw[mask[:5]]), np.median(estimates)])
