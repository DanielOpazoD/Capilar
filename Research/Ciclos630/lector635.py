"""Lectura retrospectiva del JSON de Directa 570 con cámara única."""
import numpy as np

import decision633
import inferir631
import lector627

CURRENT = "633A"
MODES = (CURRENT, lector627.CURRENT)


def spectral(a, f, args, parts, mode):
    g, separated = inferir631.predict(*args)
    value = decision633.read(a, f, g, mode)[0]
    detail = {
        "dispersionEspectral_s": float(g["dt"][0]),
        "diferenciaEntreRelojes_s": float(abs(g["t"][0] - f["t"][0])),
        "errorDeCierre": float(g["closure"][0]),
    }
    return value, separated, detail


def predict(z, q, pos, mode=CURRENT):
    if mode == lector627.CURRENT:
        return lector627.predict(z, q, pos, mode)
    if mode != CURRENT:
        raise ValueError("Lector desconocido")
    return lector627.process(z, q, pos, mode, spectral)


def analyze(doc, release_us, mode=CURRENT, csv_file=None, components=None):
    if mode not in MODES:
        raise ValueError("Modo desconocido")
    if mode == lector627.CURRENT:
        return lector627.analyze(doc, release_us, mode, csv_file, components)
    return lector627.analyze_with(
        doc, release_us, mode, csv_file, components, predict, "Redes 631"
    )


if __name__ == "__main__":
    lector627.main(CURRENT, MODES, analyze)
