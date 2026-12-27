"""Lector experimental de una única captura exportada por Directa 570."""

import json
from pathlib import Path

import inferir631
import inferir638
import lector627
import lector643
import numpy as np

import decision651
import inferir645
from huella647 import spatial

HERE = Path(__file__).resolve().parent
CURRENT = json.loads((HERE / "Adopcion652.json").read_text())["lector"]
MODES = tuple(dict.fromkeys((CURRENT, "641S")))
if CURRENT not in decision651.MODES:
    raise ValueError("No se reconoce la decisión de 652")


def measure(a, f, args, _parts, mode):
    if len(args[0]) != 1:
        raise ValueError("El lector necesita una sola exposición")
    g, _ = inferir631.predict(*args)
    h, _ = inferir638.predict(*args)
    k, parts = inferir645.predict(*args)
    answers = decision651.candidates(a, f, g, h, k, spatial(args[0]))
    before, after = answers["641S"][0], answers[mode][0]
    detail = {
        "decision641S": "con cifra" if np.isfinite(before) else "sin cifra",
        "nuevaMedicion": bool(np.isnan(before) and np.isfinite(after)),
        "medicionRetirada": bool(np.isfinite(before) and np.isnan(after)),
        "dispersionEspectral_s": float(g["dt"][0]),
        "dispersionExtendida_s": float(h["dt"][0]),
        "dispersionRedes645_s": float(k["dt"][0]),
        "diferenciaEntreRelojes_s": float(abs(h["t"][0] - k["t"][0])),
        "errorDeCierre": float(
            abs(parts[0].sum(1) - args[0][0, 20:, :13, 0].mean(1)).mean()
        ),
    }
    return after, parts, detail


def predict(z, q, pos, mode=CURRENT):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    if mode == "641S":
        return lector643.predict(z, q, pos, mode)
    return lector627.process(z, q, pos, mode, measure)


def analyze(doc, release_us, mode=CURRENT, csv_file=None, components=None):
    if mode not in MODES:
        raise ValueError("Modo desconocido")
    if mode == "641S":
        return lector643.analyze(doc, release_us, mode, csv_file, components)
    return lector627.analyze_with(
        doc, release_us, mode, csv_file, components, predict, "Redes 645"
    )


if __name__ == "__main__":
    lector627.main(CURRENT, MODES, analyze)
