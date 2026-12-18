"""Lector adicional, solo disponible de forma explícita en el laboratorio."""

from lector73 import Lector73
from politica_b73 import propose, verify


class LectorB73(Lector73):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        row.update(extraA=row["extra"], reasonB=row["reason73"])
        if row.get("profile73") is not None and not row["base"]:
            event, why = propose(row["profile73"], row["vote"]["start"])
            row.update(event=event, extra=event, reasonB=why)
        return row
