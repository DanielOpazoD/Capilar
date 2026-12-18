"""Lector local de investigación que solo puede ampliar una abstención de la cadena anterior."""

from lector70 import Lector70
from reposo69 import decode

from bandas71 import intervals, summarize
from historico71 import eligible
from inferir71 import load, predict
from paquete71 import sensors
from politica71 import checked, decide
from textura71 import extract


class Lector71(Lector70):
    def __init__(self, device="cpu"):
        super().__init__(device)
        self.rules71 = checked()
        self.models71 = load(device)
        self.enabled = False

    def analizar(self, path, *, previo=None):
        t, x = decode(path)
        return self.muestra(path, t, x, previo=previo)

    def muestra(self, path, t, x, *, previo=None):
        row = self.observar(t, x)
        old = previo or row["event"]
        row.update(base=old, event=old, extra=None)
        if "obs" not in row:
            return row
        v, s = row["vote"], row["signal"]
        if not eligible(v, s):
            row["reason71"] = "sin evidencia inicial"
            return row
        obs = row["obs"]
        native = extract(path, row["seg"], row["points"])
        q = predict(self.models71, sensors(native[None], obs["clean"], obs["vis"]))[0]
        bounds = intervals(summarize(q), self.rules71["calibration"])
        event, reason = decide(v, s, q, self.rules71)
        row.update(
            trial=q,
            reason71=reason,
            limits71=bounds,
            extra=event if old is None else None,
            event=old or event,
        )
        return row
