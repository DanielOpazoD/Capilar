"""Una exportación de Directa 570. El sitio y la retirada deben estar identificados."""

import inferir631
import lector627
import lector636
import numpy as np

import decision641
import inferir638

CURRENT = "641S"
MODES = (CURRENT, "636")


def separate(a, f, args, _parts, mode):
    g, _ = inferir631.predict(*args)
    h, parts = inferir638.predict(*args)
    times = decision641.candidates(a, f, g, h)
    answer = times[mode][0]
    before = times["636"][0]
    detail = {
        "decision636": "con cifra" if np.isfinite(before) else "sin cifra",
        "nuevaMedicion": bool(not np.isfinite(before) and np.isfinite(answer)),
        "dispersionEspectral_s": float(g["dt"][0]),
        "dispersionExtendida_s": float(h["dt"][0]),
        "diferenciaEntreRelojes_s": float(abs(h["t"][0] - g["t"][0])),
        "errorDeCierre": float(h["closure"][0]),
    }
    return answer, parts, detail


def predict(z, q, pos, mode=CURRENT):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    if mode == "636":
        return lector636.predict(z, q, pos, mode)
    return lector627.process(z, q, pos, mode, separate)


def analyze(doc, release_us, mode=CURRENT, csv_file=None, components=None):
    if mode not in MODES:
        raise ValueError("Modo desconocido")
    if mode == "636":
        return lector636.analyze(doc, release_us, mode, csv_file, components)
    return lector627.analyze_with(
        doc, release_us, mode, csv_file, components, predict, "Redes 638"
    )


if __name__ == "__main__":
    lector627.main(CURRENT, MODES, analyze)
