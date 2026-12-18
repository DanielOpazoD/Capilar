"""Extensión opcional de investigación. Se conserva íntegramente cualquier resultado previo."""

from lector76 import Lector76
from politica_b76 import extend, verify


class LectorB76(Lector76):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        old = row["event"]
        e, route = extend(
            old,
            row["quality74"],
            row["profile74"],
            row["profile75"],
            row["judge"],
            row["profile76"],
            row["route76"],
        )
        row.update(previous76=old, event=e, branchB76=route)
        if route:
            row["extra"] = e
        return row
