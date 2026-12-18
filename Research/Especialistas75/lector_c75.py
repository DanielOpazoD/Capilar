"""Aplicar a una película la repetición con seis iluminaciones alternativas."""

from contraluz75 import robust, trial
from lector_b75 import LectorB75
from luces75 import sample
from politica_c75 import verify


class LectorC75(LectorB75):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        row.update(secondary75=row["event"], reasonC75=row["reasonB75"], inverse=[])
        if row["reasonB75"] == "juez de color":
            raw = sample(row, path)
            v = trial(self.models75, raw[None])[0]
            row["inverse"] = v
            if not robust(row["profile75"], v):
                row.update(event=None, extra=None, reasonC75="iluminación alternativa")
        return row
