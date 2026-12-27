"""Análisis secundario 80C. Solo ampliar si las dos reglas admiten un cruce lento."""

import json
from regla import ROOT, decide, signal, load, predict, appearance, sense
from experto80 import accept


def agree(old, start, z):
    a = accept(start, z, json.loads((ROOT.parent / "Politica.json").read_text()))[0]
    if not a or a["t90"] < 6:
        return old
    return decide(old, start, z, json.loads((ROOT / "Umbral.json").read_text()))


class Lector80C:
    def __init__(self):
        from validar import verify

        verify()
        self.nets = load()

    def analizar(self, path):
        row, x = sense(path)
        if x is None:
            return row["event"]
        z = signal(predict(self.nets, x[None]), appearance(x[None]))[0]
        return agree(row["event"], row["seg"]["start"], z)
