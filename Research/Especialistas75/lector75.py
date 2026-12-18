"""Lectura local experimental. No se activa la vía de servicio."""

from lector_b74 import LectorB74
from politica75 import decide, verify

from inferir75 import load
from luces75 import sample
from perfiles75 import signatures


class Lector75(LectorB74):
    def __init__(self):
        super().__init__()
        verify()
        self.models75 = load()
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        raw = sample(row, path)
        profile = signatures(self.models75, raw[None])[0] if raw is not None else None
        old = row["event"]
        event, reason = decide(old, row["quality74"], row["profile74"], profile)
        row.update(
            previous74=old,
            event=event,
            profile75=profile,
            reason75=reason,
            extra=None if old else event,
        )
        return row
