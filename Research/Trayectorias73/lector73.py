"""Lector de MP4 aislado del motor de servicio."""

from historico71 import eligible
from local72 import LectorLocal72
from paquete71 import sensors
from senales72 import describe as earlier
from textura71 import extract

from evidencia73 import describe
from inferir73 import load, predict
from politica73 import check, decide


class Lector73(LectorLocal72):
    def __init__(self):
        super().__init__()
        self.rule73 = check()
        self.models73 = load()
        self.families = [m.family for m in self.models73]
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        # Deshacer únicamente la propuesta experimental no promovida de 72A.
        row.update(
            event=row["base"],
            extra=None,
            reason73="ya medido" if row["base"] else "sin acceso",
        )
        if row["base"] or not eligible(row.get("vote"), row.get("signal")):
            return row
        a = earlier(row["vote"], row["signal"], row["trial"], row["spectral"])
        obs = row["obs"]
        data = sensors(
            extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"]
        )
        features = describe(a, predict(self.models73, data)[0], self.families)
        proposal, why = decide(features, row["vote"]["start"], self.rule73)
        row.update(event=proposal, extra=proposal, reason73=why, profile73=features)
        return row

    def medir(self, frames, tiempos, *, previo):
        return previo
