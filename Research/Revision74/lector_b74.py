"""Segunda lectura de laboratorio, aislada de la ruta de servicio."""

from paquete71 import sensors
from textura71 import extract

from lector74 import Lector74
from politica_b74 import robust, verify
from sensibilidad74 import analyze


class LectorB74(Lector74):
    def __init__(self):
        super().__init__()
        verify()

    def muestra(self, path, t, x, *, previo=None):
        z = super().muestra(path, t, x, previo=previo)
        z.update(first74=z["event"], simulations=None)
        if z["extra"]:
            obs = z["obs"]
            data = sensors(
                extract(path, z["seg"], z["points"])[None], obs["clean"], obs["vis"]
            )
            trials = analyze(self.models74, data)[0]
            z["simulations"] = trials
            if not robust(z["event"], trials):
                z.update(event=None, extra=None, reason74="dependencia de luz temprana")
        return z
