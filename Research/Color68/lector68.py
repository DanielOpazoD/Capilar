"""Adaptador de investigación sobre un video terminado. Se conserva el evento que ya emitió 67."""

import numpy as np
import torch
from inferir67 import load as tracker
from inferir67 import run as track
from relevo67 import read

from banco68 import HERE
from combinar68 import fill
from decisiones68 import POLICY, apply, manifest
from evidencia68 import SHIFTS, build, inputs
from inferir68 import load, run
from muestras68 import observe


class Lector68:
    def __init__(self, device=None):
        policy = read(POLICY)
        if policy["sources"] != manifest():
            raise ValueError("La política y los archivos no coinciden.")
        if device is None:
            device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.rule = policy["rule"]
        self.tracker = [tracker(i, device) for i in range(3)]
        self.networks = load(device)
        result = HERE / "Resultados.json"
        self.active = bool(
            policy["active"] and result.is_file() and read(result).get("recommend", False)
        )

    def reconstruir(self, frames, tiempos):
        x = np.asarray(frames)
        t = np.asarray(tiempos, dtype=float)
        if x.ndim != 4 or x.shape[1:] != (80, 48, 3) or x.dtype != np.uint8 or t.shape != (len(x),):
            raise ValueError("Se requieren cuadros BGR uint8 de 48 × 80 y sus marcas de tiempo.")
        if len(x) < 6 or len(x) > 64 or not np.isfinite(t).all() or np.any(np.diff(t) <= 0.0):
            return None
        t = t - t[0]
        if np.max(np.abs(t - np.arange(len(t)) / 4)) > 0.05 + 1.0e-8:
            return None
        z, q = track(self.tracker, x[None])
        p = observe(x, z[0], q[0], t)
        if not p["ok"]:
            return None
        est = {k: v[0] for k, v in run(self.networks, p["pix"][None], p["rest"][None]).items()}
        rgb = np.clip((est["base"] + est["delta"]).mean(0), 0.0, 255.0)
        use = (
            (p["visible"] > 0.55)
            & ((t - p["start"])[:, None] >= 0.60)
            & ((t - p["start"])[:, None] <= 10.0)
        )
        # Los valores bajo oclusión y antes de despejar el tejido se devuelven como ausentes.
        color = np.where(use[..., None], rgb, np.nan)
        rgbError = np.where(use, 12.0 * est["noise"].mean(0), np.nan)
        args = inputs(p, est, q[0], t)
        votes = fill([build(*args, s) for s in SHIFTS])
        return dict(
            rgb=color,
            estimatedError=rgbError,
            visible=use,
            xy=p["xy"],
            votes=votes,
            onset=float(p["start"]),
            t=t,
        )

    def candidato(self, frames, tiempos, *, previo):
        if previo is not None:
            return previo
        r = self.reconstruir(frames, tiempos)
        return None if r is None else apply(None, r["votes"], self.rule)

    def medir(self, frames, tiempos, *, previo):
        if not self.active or previo is not None:
            return previo
        return self.candidato(frames, tiempos, previo=previo)
