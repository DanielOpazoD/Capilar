"""La autorización para corregir un reloj es distinta de la de emitir un reloj nuevo."""

import numpy as np

import decision633

MODES = ("629", "636T", "636")


def consensus(readings):
    ref = readings["629"]
    before = np.isfinite(ref)
    previous = np.isfinite(readings["630S"])
    prudent = np.isfinite(readings["633R"])
    spectral = readings["633C"]
    # El veto de ambas familias de selectores retira una cifra previa.
    # La corrección temporal puede operar sin abrir una admisión.
    keep = before & (previous | prudent)
    corrected = np.where(keep, readings["632T"], np.nan)
    # Las dos generaciones comparten señales. Exigir acuerdo reduce, pero
    # no elimina, los errores debidos a una explicación óptica común.
    rescue = ~before & np.isfinite(spectral) & (prudent | previous)
    return {"629": ref, "636T": corrected, "636": np.where(rescue, spectral, corrected)}


def candidates(a, f, g):
    return consensus(decision633.candidates(a, f, g))


def read(a, f, g, mode):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    return candidates(a, f, g)[mode]
