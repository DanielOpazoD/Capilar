"""Probar identidad material cerca del centro y en cuatro sectores del pulpejo."""

from dataclasses import dataclass

import cv2 as cv
import numpy as np
from mapa241 import GRID, GROUPS, Map241, basis

TIP = GROUPS["mapa"]
QUADS = np.array(
    [
        (GRID[:, 0] * x > 0.2) & (GRID[:, 1] * y > 0.2)
        for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1))
    ]
)
CORE = np.linalg.norm(GRID, axis=1) < 0.51


def count(valid):
    return (QUADS & valid).sum(1)


def deformation(uv, radius, reference, current, keep, quality):
    # Estimar movimiento del conjunto con las zonas visibles. El ajuste elástico
    # no decide qué color tiene una posición sin observación.
    a = basis(uv)
    z = (current - reference) / radius
    w = keep * quality
    for tolerance in [0.18, 0.07, 0.035]:
        m = a.T * w
        p = np.linalg.solve(
            m @ a + np.diag([0.0001, 0.006, 0.006, 0.14, 0.14, 0.18]), m @ z
        )
        error = np.linalg.norm(a @ p - z, axis=1)
        w = keep * quality / (1 + (error / tolerance) ** 2)
    return p


@dataclass
class Reading:
    # Una fila por método. Original, prueba posterior de 241 y dos pruebas nativas.
    admitted: np.ndarray
    masks: np.ndarray
    counts: np.ndarray
    center: bool
    corr: np.ndarray
    green: np.ndarray
    blue: np.ndarray
    xy: np.ndarray

    def signal(self, index, channel="verde"):
        if not self.admitted[index]:
            return None
        values = self.green if channel == "verde" else self.green - self.blue
        if not np.isfinite(values[self.masks[index]]).all():
            return None
        if index < 2:
            return float(np.median(values[self.masks[index]]))
        # El mismo peso para cada cuadrante y para el núcleo. No sustituir blancos.
        zones = [
            float(np.median(values[self.masks[index] & mask]))
            for mask in [*QUADS, CORE]
        ]
        return float(np.median(zones))


class Reader248:
    def __init__(self, reference, center, axis):
        self.engine = Map241(reference, center, axis)
        self.xy = self.engine.xy[TIP]
        self.radius = self.engine.radius
        # Malla local de la imagen nativa. El tamaño se adapta al radio observado.
        m = max(3, min(24, round(0.18 * self.radius)))
        grid = np.linspace(-0.18, 0.18, 2 * m + 1, dtype="f")
        self.uv = GRID[:, None] + np.stack(np.meshgrid(grid, grid), -1).reshape(
            1, -1, 2
        )
        self.pts = self.engine.center + self.uv @ self.engine.rot
        self.basis = basis(self.uv.reshape(-1, 2))
        self.scale = 2 * m + 1
        self.template = self.descriptor(reference, self.pts)

    def descriptor(self, image, points):
        vals = cv.remap(image, points.astype("f"), None, cv.INTER_LINEAR)
        v = (0.5 * vals[..., 1] + 0.5 * vals[..., 0]).astype("f")
        n = self.scale
        # Cada parche es un canal, sin suavizar entre regiones del dedo.
        data = np.ascontiguousarray(v.reshape(25, n, n).transpose(1, 2, 0))
        smooth = cv.GaussianBlur(data, (0, 0), max(0.6, n * 0.053))
        band = smooth - cv.GaussianBlur(smooth, (0, 0), max(1.4, n * 0.185))
        x = band.reshape(-1, 25).T
        x = x - x.mean(1, keepdims=True)
        return x / np.maximum(0.05, np.linalg.norm(x, axis=1, keepdims=True))

    def read(self, frame):
        s = self.engine.read(frame)
        valid = s.valid[TIP]
        xy = s.xy[TIP]
        green = s.green[TIP]
        blue = s.blue[TIP]
        q = s.quality[TIP]
        corr = np.zeros(25)
        restored = np.zeros(25, bool)
        if valid.any():
            p = deformation(GRID, self.radius, self.xy, xy, valid, q)
            warp = self.pts + self.radius * (self.basis @ p).reshape(self.pts.shape)
            # Ancla válida local para las diferencias que la malla no explica.
            correction = xy - self.xy - self.radius * (basis(GRID) @ p)
            warp += valid[:, None, None] * correction[:, None] * 0.38
            corr = (self.template * self.descriptor(frame, warp)).sum(1)
            # Solo recuperar ubicaciones sin flujo propio si el mismo relieve
            # se vuelve a observar allí en el cuadro actual. Medir color real.
            xy = xy.copy()
            xy[~valid] = warp[~valid, self.scale**2 // 2]
            g, available, _, b = self.engine.measure(frame, xy)
            restored = ~valid & available & self.engine.ok[TIP] & (corr > 0.82)
            green = np.where(restored, g - self.engine.rest[TIP], green)
            blue = np.where(restored, b - self.engine.blue_ref[TIP], blue)
        strong = valid & (corr > 0.60)
        four = bool(np.all(count(valid) > 0))

        def supported(mask):
            core = bool(
                mask[12]
                and corr[12] > 0.76
                and mask[CORE].sum() >= 6
                and np.median(corr[CORE]) > 0.71
            )
            counts = count(mask)
            return bool(core and counts.min() >= 2 and mask.sum() >= 16), counts, core

        native, _, _ = supported(strong)
        expanded = strong | restored
        assisted, counts, core = supported(expanded)
        masks = np.stack([valid, valid, strong, expanded])
        return Reading(
            np.array([valid.any(), four, native, assisted]),
            masks,
            counts,
            core,
            corr,
            green,
            blue,
            xy,
        )
