"""Lectura local de investigación. En servicio se mantiene el resultado previo."""

from bandas71 import intervals, summarize
from historico71 import eligible
from inferir71 import predict as predict71
from lector71 import Lector71
from paquete71 import sensors
from politica71 import decide as decide71
from textura71 import extract

from inferir72 import load, predict
from politica72 import checked, decide


class Lector72(Lector71):
    def __init__(self, device="cpu"):
        super().__init__(device)
        self.rules72 = checked()
        self.models72 = load(device)
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = self.observar(t, x)
        past = previo or row["event"]
        row.update(base=past, event=past, extra=None, reason72="sin evidencia inicial")
        v, s = row.get("vote"), row.get("signal")
        if not eligible(v, s):
            return row
        obs = row["obs"]
        native = extract(path, row["seg"], row["points"])
        data = sensors(native[None], obs["clean"], obs["vis"])
        q = predict71(self.models71, data)[0]
        event, why = decide71(v, s, q, self.rules71)
        old = past or event
        row.update(
            trial=q,
            reason71=why,
            limits71=intervals(summarize(q), self.rules71["calibration"]),
            base=old,
            event=old,
            reason72="ya medido",
        )
        if old is not None:
            return row
        h = predict(self.models72, data)[0]
        event, why = decide(v, s, q, h, self.rules72)
        row.update(spectral=h, reason72=why, extra=event, event=event)
        return row
