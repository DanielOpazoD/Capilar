"""Referencia externa por zona y diagnóstico de discrepancia con la falange."""

import json
from pathlib import Path

import numpy as np

_DATA = json.loads(Path(__file__).with_name("Respuesta392.json").read_text())
_INVERSE = np.asarray(_DATA["inverse"])
_RESPONSE = np.asarray(_DATA["response"])
_PROJECTION = np.array([.74, .26])


def _smooth(x):
    a = np.pad(x, ((0, 0), (1, 1), (0, 0)), mode="edge")
    return (a[:, :-2] + 2 * a[:, 1:-1] + a[:, 2:]) / 4


def _chroma(x):
    return x[..., 1:] - x[..., :1]


def reference(r, confidence, response=_RESPONSE):
    """Predicción por zona, confianza y desacuerdo. No recibe tejido diana."""
    ext = _chroma(r[..., :3])
    shaft = _chroma(r[..., 3:6])
    trust, spread, scatter, count = np.moveaxis(confidence, 2, 0)
    jitter = np.mean(((ext - _smooth(ext)) / 1.5) ** 2, axis=2)
    support = (trust.clip(0, 1) * (count / 2).clip(0, 1)
               / (1 + (spread / 3) ** 2 + jitter))
    # Si hay discrepancia, la referencia exterior se atenúa sin sustituirla por tejido.
    disagreement = np.linalg.norm(ext - shaft, axis=2)
    conflict = disagreement / (3 + np.maximum(scatter, 0))
    confidence = support / (1 + np.maximum(0, conflict - 1) ** 2)
    usable = (count >= 2) & (trust >= .4) & (confidence >= .2)
    gain = ext @ response.T
    return (np.where(usable[..., None], gain, 0.),
            np.where(usable, confidence, 0.),
            np.where(count > 0, np.minimum(conflict, 4), 0.))


def extract(z):
    """N × 38 × 16. Las trece zonas se anulan si el testigo no es utilizable."""
    valid = np.asarray(z["valid"], bool)
    n = len(valid)
    if valid.shape != (n,):
        raise ValueError("Máscara inválida")
    a = {}
    for k, shape in (("g", (38, 13)), ("b", (38, 13)), ("ref", (38, 15)),
                     ("confidence", (38, 4)), ("noise", ())):
        a[k] = np.asarray(z[k], float)
        if a[k].shape != (n, *shape) or not np.isfinite(a[k]).all():
            raise ValueError(f"Perfil inválido en {k}")
    if not n:
        return np.empty((0, 38, 16), dtype="f")
    r = a["ref"]
    prior = _chroma((r @ _INVERSE).clip(-20, 20)) @ _PROJECTION
    gain, confidence, conflict = reference(r, a["confidence"])
    raw = .74 * a["g"] + .26 * a["b"] + prior[..., None]
    # La escala fija evita amplificar cambios cuando la compresión es débil.
    out = np.concatenate([
        np.where(confidence[..., None] > 0, ((raw - gain) / 25).clip(-2, 3), 0),
        confidence[..., None], conflict[..., None], np.median(gain, 2, keepdims=True) / 10,
    ], axis=2)
    out[~valid] = 0
    return out.astype("f")
