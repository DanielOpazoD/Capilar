"""Contraste en 13 regiones bajo dos testigos de iluminación independientes del ROI."""

import json
from pathlib import Path

import numpy as np

WIDTH = 20
CHANNELS = tuple(f"zona_{i}" for i in range(13)) + (
    "correccion",
    "desacuerdo",
    "peso_externo",
    "verde_rojo",
    "azul_rojo",
    "avance_minimo",
    "avance_maximo",
)
# Solo para invertir la transformación previa de los perfiles g y b.
_COEF = np.asarray(
    json.loads(
        (Path(__file__).resolve().parent.parent / "Ciclos342/Luz342.json").read_text()
    ),
    dtype=np.float64,
)


def _smooth(x):
    p = np.pad(x, ((0, 0), (1, 1), (0, 0)), mode="edge")
    return (p[:, :-2] + 2 * p[:, 1:-1] + p[:, 2:]) / 4


def _chroma(x):
    return x[..., 1:] - x[..., :1]


def _project(x):
    return 0.74 * x[..., 0] + 0.26 * x[..., 1]


def _references(r, confidence):
    ext = _chroma(r[:, :, :3])
    shaft = _chroma(r[:, :, 3:6])
    # La mezcla depende exclusivamente de los dos testigos, nunca del color objetivo.
    trust, spread, scatter, quadrants = np.moveaxis(confidence, 2, 0)
    we = trust.clip(0, 1) * (quadrants / 3).clip(0, 1) / (1 + (spread / 3) ** 2)
    ws = 1 / (1 + (scatter / 3) ** 2)

    # Penalizar cambios abruptos de solo una referencia.
    def jitter(x):
        return np.mean(np.square((x - _smooth(x)) / 1.5), axis=2)

    we /= 1 + jitter(ext)
    ws /= 1 + jitter(shaft)
    alpha = we / np.maximum(we + ws, 1e-12)
    alpha = _smooth(alpha[:, :, None])[:, :, 0]
    alpha = np.where(we > 0, alpha, 0)
    mix = shaft + alpha[:, :, None] * (ext - shaft)
    return np.where((we > 0)[:, :, None], ext, shaft), shaft, alpha, mix


def extract(z):
    """(N,38,20) float32. Perfiles retrospectivos con el mismo origen que red367."""
    valid = np.asarray(z["valid"], dtype=bool)
    n = len(valid)
    arrays = {}
    for key, tail in (
        ("g", (38, 13)),
        ("b", (38, 13)),
        ("ref", (38, 15)),
        ("confidence", (38, 4)),
        ("noise", ()),
    ):
        x = np.asarray(z[key], dtype=np.float64)
        if x.shape != (n, *tail) or not np.isfinite(x).all():
            raise ValueError(f"Perfil no válido en {key}")
        arrays[key] = x
    if valid.shape != (n,):
        raise ValueError("Máscara inválida")
    if n == 0:
        return np.zeros((0, 38, WIDTH), dtype=np.float32)
    r = arrays["ref"]
    prior = _chroma((r @ _COEF).clip(-20, 20))
    ext, shaft, alpha, mix = _references(r, arrays["confidence"])
    # El ajuste es común en log RGB. La señal propia de cada zona conserva su amplitud.
    raw = np.stack([arrays["g"], arrays["b"]], axis=-1)
    correction = prior - mix
    local = raw + correction[:, :, None, :]
    s = _project(local)
    early = np.percentile(s[:, :4], 75, axis=1, keepdims=True)
    amplitude = np.maximum(
        0, 0.75 * early + 0.25 * np.median(early, axis=2, keepdims=True)
    )
    scale = np.hypot(amplitude, 2.5 * np.maximum(0.6, arrays["noise"][:, None, None]))
    den = np.median(scale, axis=2)

    # Contrastar cada intervalo de un segundo con una referencia fija por trayectoria.
    def progress(ref):
        corrected = s + _project(mix - ref)[:, :, None]
        shape = _smooth((corrected / scale).clip(-1.5, 2.5))
        lag = np.maximum(0, np.arange(38) - 4)
        return np.median(shape[:, lag] - shape, axis=2)

    pe, ps = progress(ext), progress(shaft)
    colors = np.median(local, axis=2) / den[:, :, None]
    aux = np.stack(
        [
            _project(correction) / den,
            _project(ext - shaft) / den,
            alpha,
            colors[:, :, 0],
            colors[:, :, 1],
            np.minimum(pe, ps),
            np.maximum(pe, ps),
        ],
        axis=2,
    )
    output = np.concatenate([_smooth((s / scale).clip(-1.5, 2.5)), aux], axis=2)
    output[~valid] = 0
    return output.astype(np.float32)
