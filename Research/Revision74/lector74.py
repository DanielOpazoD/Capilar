"""Lectura retrospectiva de una toma. La vía de servicio hereda el resultado sin modificar."""

import inferir73
import numpy as np
from lector_b73 import LectorB73
from paquete71 import sensors
from politica74 import check, decide
from textura71 import extract

from base74 import observed, quality
from evidencia74 import signal
from inferir74 import load
from lecturas74 import identify


class Lector74(LectorB73):
    def __init__(self):
        super().__init__()
        check()
        self.models74 = load()
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        old = row["event"]
        q = observed(row.get("vote"), row.get("signal"))
        profile = None
        t73 = old["t90"] if old else None
        if quality(old, q):
            obs = row["obs"]
            data = sensors(
                extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"]
            ).astype("e")
            assert data.shape == (1, 38, 13, 24)
            a = identify(data, self.models74, self.models72)
            profile = signal(
                *(a[k][0] for k in ("current", "progress", "spectrum", "stress"))
            )
            if row["base"] and t73 >= 5.5:
                y = inferir73.predict(self.models73, data, stress=False)[0, 0]
                z = float(np.median(y[:, 1:3])) + q["start"] - old["onset"]
                if 0 < z <= 10:
                    t73 = z
        event, reason = decide(old, q, profile, t73)
        row.update(
            original73=old,
            profile74=profile,
            quality74=q,
            review73=t73,
            reason74=reason,
            event=event,
            extra=event if not old else None,
        )
        return row
