"""Lector de investigación de un solo MP4. La vía de servicio sigue desactivada."""

from lector_c75 import LectorC75
from luces75 import sample
from politica76 import decide, verify

from inferir76 import load
from perfiles76 import signatures
from selector76 import choose


class Lector76(LectorC75):
    def __init__(self):
        super().__init__()
        verify()
        self.models76 = load()
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        before = row["event"]
        signal = sample(row, path)
        z = signatures(self.models76, signal[None])[0] if signal is not None else None
        q, x74, d, j = (
            row["quality74"],
            row["profile74"],
            row["profile75"],
            row["judge"],
        )
        route = choose(x74, d, z) if z else None
        new, why = decide(before, q, x74, d, j, z, route)
        row.update(
            previous75C=before,
            profile76=z,
            route76=route,
            event=new,
            reason76=why,
            extra=new if not before else None,
        )
        return row
