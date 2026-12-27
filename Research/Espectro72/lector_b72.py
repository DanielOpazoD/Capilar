"""Prototipo de investigación, nunca activo en la vía de servicio."""

from paquete71 import sensors
from textura71 import extract

from local72 import LectorLocal72
from politica_b72 import certify, verify
from robustez72 import compute
from senales72 import describe


class LectorB72(LectorLocal72):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        row.update(acceptedA=row["extra"], reasonB=row["reason72"])
        if row["extra"] is None:
            return row
        obs = row["obs"]
        values = sensors(extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"])[0]
        check = compute(self.models72, [("video", values)])["video"]
        a = describe(row["vote"], row["signal"], row["trial"], row["spectral"])
        why = certify(a, check)
        row.update(robustness=check, reasonB=why or "adicional")
        if why:
            row.update(extra=None, event=row["base"])
        return row
