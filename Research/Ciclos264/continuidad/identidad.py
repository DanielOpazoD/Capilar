"""Buscar simultáneamente el centro y un segundo parche del mismo dedo."""

import cv2 as cv
import numpy as np

cv.setNumThreads(1)


def relief(x):
    # Contraste local para no fijar el tono de perfusión del primer cuadro.
    x = x.astype("f")
    low = cv.GaussianBlur(x, (0, 0), 2.3)
    z = x - low
    return z / np.sqrt(cv.blur(z * z, (11, 11)) + 12)


class Identity:
    """Trabaja en píxeles de la imagen de seguimiento. No recibe una pareja ni etiquetas."""

    def __init__(self, first, origin, axis):
        self.d = float(np.linalg.norm(axis))
        if self.d < 24:
            raise ValueError("Diámetro insuficiente")
        self.origin = np.asarray(origin, dtype=float)
        self.r = max(5, round(0.21 * self.d))
        self.a = np.asarray(axis, dtype=float) * 0.56
        self.maps = []
        self.fine = relief(first)
        src = self.fine
        center = self.origin
        self.half = round(0.27 * self.d)
        self.size = (2 * self.half + 1,) * 2
        self.ref = [
            cv.getRectSubPix(self.fine, self.size, tuple(self.origin + a))
            for a in [np.zeros(2), self.a]
        ]

        for angle in (0, -6, 6, -12, 12):
            affine = cv.getRotationMatrix2D(tuple(center), angle, 1.0)
            context = cv.warpAffine(src, affine, src.shape[::-1])
            shift = np.rint(affine[:, :2] @ self.a).astype(int)

            def piece(at):
                start = np.rint(at).astype(int) - self.r
                x, y = start
                size = self.r * 2 + 1
                if x < 0 or y < 0 or x + size > src.shape[1] or y + size > src.shape[0]:
                    raise ValueError("Parche fuera de la imagen")
                return context[y : y + size, x : x + size].copy()

            self.maps.append((piece(center), piece(center + shift), shift, angle))

    def locate(self, gray):
        fine = relief(gray)
        v = fine
        # Exigir dos correlaciones. El control geométrico es la separación
        # predicha por la rotación que las dos partes deben compartir.
        response = None
        poses = []
        for a, b, (u, w), angle in self.maps:
            m = cv.matchTemplate(v, a, cv.TM_CCORR_NORMED)
            n = cv.matchTemplate(v, b, cv.TM_CCORR_NORMED)
            moved = np.roll(n, (-w, -u), (0, 1))
            if w > 0:
                moved[-w:] = -1
            elif w < 0:
                moved[:-w] = -1
            if u > 0:
                moved[:, -u:] = -1
            elif u < 0:
                moved[:, :-u] = -1
            score = 0.25 * (m + moved) + 0.5 * np.minimum(m, moved)
            score[np.minimum(m, moved) < 0.20] = -1
            poses.append((angle, score))
            response = score if response is None else np.maximum(response, score)
        _, best, _, (i, j) = cv.minMaxLoc(response)
        if best < 0.32:
            return None
        cv.circle(response, (i, j), int(0.30 * self.d), -1, -1)
        if best - cv.minMaxLoc(response)[1] < 0.08:
            return None
        angle = max(poses, key=lambda p: p[1][j, i])[0]
        center = np.array([i + self.r, j + self.r], float)
        rot = cv.getRotationMatrix2D((0, 0), angle, 1.0)[:, :2]
        # Corroboración subpíxel contra la textura original de los dos parches.
        aligned = []
        scores = []
        for patch, offset in zip(self.ref, [np.zeros(2), rot @ self.a]):
            point = center + offset
            radius = self.half + 6
            if np.any(point < radius) or np.any(point + radius >= fine.shape[::-1]):
                return None
            sample = cv.getRectSubPix(fine, (2 * radius + 1,) * 2, tuple(point))
            warp = np.column_stack((rot, radius - rot @ np.full(2, self.half))).astype(
                "f"
            )
            try:
                quality, warp = cv.findTransformECC(
                    patch,
                    sample,
                    warp,
                    cv.MOTION_EUCLIDEAN,
                    (cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 12, 1e-5),
                    None,
                    3,
                )
            except cv.error:
                return None
            if not np.isfinite(quality):
                return None
            scores.append(quality)
            aligned.append(point + warp @ np.array([self.half, self.half, 1]) - radius)
        if (
            abs(np.linalg.norm(aligned[1] - aligned[0]) - np.linalg.norm(self.a))
            > 0.04 * self.d
        ):
            return None
        self.score = min(scores)
        self.aligned = aligned[0]
        return aligned[0] if self.score >= 0.94 else None
