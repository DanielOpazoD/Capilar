"""La red no elige la posición a partir del tiempo resultante."""

from decision538 import describe
import numpy as np


def inspect(a):
    steady, score, t, why, b = describe(a[:118])
    # Corrección empírica de anticipación, solo con margen de observación.
    if b > 0:
        t += 0.15
    identity, confidence, second, veto, support, bg, gap = a[118:125]
    if confidence < 0.90 or second > 0.05 or veto or identity < 0.86:
        return False, score, t, "contacto", b
    if support < 0.40 or bg < 0.9:
        return False, score, t, "saturación", b
    return steady, score, t, why, b


def choose(a, cuts):
    ok, s, t, w, b = inspect(a)
    if ok and b == 2 and len(a) == 250 and s > 0.63:
        ready, prev, earlier, _, band = inspect(a[125:])
        if ready and band == 1 and prev > cuts[1] and abs(earlier - t) < 0.22:
            return earlier, "confirmada a 3 s"
    if ok and s > cuts[b]:
        return t, "aceptada"
    return np.nan, "evidencia insuficiente" if ok else w
