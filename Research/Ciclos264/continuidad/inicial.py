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
        src = relief(first)
        for angle in (0, -6, 6, -12, 12):
            affine = cv.getRotationMatrix2D(tuple(self.origin), angle, 1.0)
            context = cv.warpAffine(src, affine, (first.shape[1], first.shape[0]))
            shift = np.rint(affine[:, :2] @ self.a).astype(int)

            def piece(at):
                start = np.rint(at).astype(int) - self.r
                x, y = start
                size = self.r * 2 + 1
                if x < 0 or y < 0 or x + size > src.shape[1] or y + size > src.shape[0]:
                    raise ValueError("Parche fuera de la imagen")
                return context[y : y + size, x : x + size].copy()

            self.maps.append((piece(self.origin), piece(self.origin + shift), shift))

    def locate(self, gray):
        v = relief(gray)
        # Exigir dos correlaciones. El control geométrico es la separación
        # predicha por la rotación que las dos partes deben compartir.
        response = None
        for a, b, (u, w) in self.maps:
            m = cv.matchTemplate(v, a, cv.TM_CCOEFF_NORMED)
            n = cv.matchTemplate(v, b, cv.TM_CCOEFF_NORMED)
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
            response = score if response is None else np.maximum(response, score)
        _, best, _, (i, j) = cv.minMaxLoc(response)
        if best < 0.36:
            return None
        cv.circle(response, (i, j), int(0.30 * self.d), -1, -1)
        if best - cv.minMaxLoc(response)[1] < 0.08:
            return None
        return np.array([i + self.r, j + self.r], float)
