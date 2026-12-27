"""Single-film offline API. Never activates the service path."""

import json
from lector76 import Lector76
from luces75 import sample
from vigilancia75 import analyze
from evaluar77 import verify
from inferir77 import predict, load
from modelo77 import outputs
from politica77 import revise, candidate
from rasgos77 import HERE, batch


class Lector77(Lector76):
    def __init__(self):
        super().__init__()
        verify()
        self.nets77 = load()
        self.rules77 = json.loads((HERE / "Politica.json").read_text())
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        prior = row["event"]
        row.update(
            previous76=prior,
            proposal77=None,
            reason77="sin perfil",
            duration77=float(t[-1] - t[0]),
        )
        signal = sample(row, path)
        if signal is None:
            row["reason77"] = row.get("reason") or row["reason76"]
            return row
        raw = signal[None]
        z = dict(
            q=row["quality74"],
            x=row["profile74"],
            d=row["profile75"],
            z=row["profile76"],
            route=row["route76"],
            judge=row["judge"] or analyze(raw)[0],
            new=prior,
        )
        p = predict(self.nets77, raw)
        a = outputs([z], batch([z], raw), False)[0]
        b = outputs([z], batch([z], raw, p), True)[0]
        proposal = candidate(z, a, b)
        event = revise(prior, z["q"], proposal, self.rules77)
        why = (
            "revisión" if prior else ("rescate" if event else "evidencia insuficiente")
        )
        row.update(
            proposal77=proposal,
            reason77=why,
            event=event,
            extra=event if not prior else None,
        )
        return row
