"""Adaptador local de investigación. Todo archivo real queda excluido del entrenamiento."""

import numpy as np
from inferir67 import load as tracker
from inferir67 import run as track
from inferir68 import load as optics

from banco69 import HERE
from banco_lectura69 import read
from decision69 import checked, decide
from inferir69 import load, predict
from muestras69 import inputs, pack
from reposo69 import points, segment


class Lector69:
    def __init__(self, device="cpu"):
        self.rule = checked()
        self.tracker = [tracker(k, device) for k in range(3)]
        self.optics = optics(device)
        self.nets = load(device)
        report = HERE / "Resultados.json"
        self.enabled = bool(
            report.exists() and read(report).get("recommend", False) and self.rule.get("active", False)
        )

    def observar(self, t, x, *, touch=None, hz=30):
        x = np.asarray(x)
        t = np.asarray(t, dtype=float)
        if x.dtype != np.uint8 or x.shape != (len(t), 80, 48, 3) or t.shape != (len(t),) or len(t) < 2:
            raise ValueError("Se necesitan cuadros BGR de 48 × 80 con tiempos.")
        if not np.isfinite(t).all() or np.any(np.diff(t) <= 0.0):
            raise ValueError("Reloj no válido.")
        if hz not in (4, 15, 30):
            raise ValueError("Frecuencia desconocida.")
        if touch is not None and (
            np.shape(touch) != (2,)
            or not np.isfinite(touch).all()
            or np.any(np.asarray(touch) < 0)
            or np.any(np.asarray(touch) > [47, 79])
        ):
            raise ValueError("Centro fuera de imagen.")
        t = t - t[0]
        x = x[t < 40]
        t = t[t < 40]
        seg = segment(t, x)
        if isinstance(seg, str):
            return dict(reason=seg, event=None)
        z, q = track(self.tracker, x[seg["ids"]][None])
        p = points(t, x, seg, z[0], q[0], touch=touch, hz=hz)
        if isinstance(p, str):
            return dict(reason=p, event=None)
        obs = pack(*(v[None] for v in inputs(p)), self.optics)
        evidence = predict(self.nets, obs)[0]
        evidence.update(start=seg["start"], delta=p["delta"], stable=p["stable"], support=p["support"])
        event, reason = decide(evidence, self.rule)
        return dict(seg=seg, points=p, obs=obs, vote=evidence, event=event, reason=reason)

    def candidato(self, frames, tiempos, *, previo):
        if previo is not None:
            return previo
        return self.observar(tiempos, frames)["event"]

    def medir(self, frames, tiempos, *, previo):
        if not self.enabled or previo is not None:
            return previo
        return self.candidato(frames, tiempos, previo=None)
