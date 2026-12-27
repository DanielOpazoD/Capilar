"""Exploración posterior. Continuidad entre vecinos sin extrapolar colores."""

import numpy as np

from cuadrantes248 import CORE, Reader248, count


class Neighbor(Reader248):
    def descriptor(self, image, points):
        desc = super().descriptor(image, points)
        self.captured = desc
        return desc

    def observe(self, frame):
        self.captured = None
        result = self.read(frame)
        return result, self.captured


def bridge(result, descriptor, previous=None):
    # Mantener siempre el control global contra la referencia principal.
    # Comparar relieve local solo en posiciones válidas de ambos cuadros.
    if result.admitted[2]:
        return result.masks[2].copy(), False
    if previous is None or not result.admitted[1] or descriptor is None:
        return None, False
    other, other_valid = previous
    valid = other_valid & result.masks[0]
    local = (descriptor * other).sum(1)
    keep = valid & (local > 0.60)
    admitted = bool(
        keep[12]
        and local[12] > 0.76
        and keep[CORE].sum() >= 6
        and np.median(local[CORE]) > 0.71
        and count(keep).min() >= 2
        and keep.sum() >= 16
        and result.corr[12] > 0.25
        and np.median(result.corr[CORE]) > 0.25
    )
    return (keep, True) if admitted else (None, False)


def advance(observation, previous=None):
    result, features = observation
    valid, used = bridge(result, features, previous)
    link = (features, result.masks[0]) if valid is not None else None
    return valid, used, link
