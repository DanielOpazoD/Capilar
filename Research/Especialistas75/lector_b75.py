"""Segundo lector de investigación. La interfaz de servicio hereda exactamente la anterior."""

from lector75 import Lector75
from luces75 import sample
from politica_b75 import decide, verify
from vigilancia75 import analyze


class LectorB75(Lector75):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        o = super().muestra(path, t, x, previo=previo)
        old = o["previous74"]
        raw = sample(o, path) if not old else None
        judge = analyze(raw[None])[0] if raw is not None else None
        point, why = decide(old, o["quality74"], o["profile74"], o["profile75"], judge)
        o.update(
            initial75=o["event"],
            judge=judge,
            event=point,
            reasonB75=why,
            extra=point if not old else None,
        )
        return o
