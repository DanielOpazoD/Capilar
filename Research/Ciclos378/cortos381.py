"""Localizador de retirada en segmentos cortos, sin completar cuadros ausentes."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np


def read(path, limit=40.0):
    if not Path(path).is_file():
        raise ValueError("Archivo ausente")
    cv.setNumThreads(1)
    v = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    stamps, frames = [], []
    try:
        if not v.isOpened():
            raise ValueError("Formato de video no disponible")
        while True:
            ok, im = v.read()
            if not ok:
                break
            t = v.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not stamps:
                base = t
            t -= base
            if not np.isfinite(t) or (stamps and t <= stamps[-1]):
                raise ValueError("Reloj inválido")
            if t >= limit:
                break
            if abs(im.shape[1] / im.shape[0] - 9 / 16) > 0.04:
                raise ValueError("Se necesita un video vertical 9∶16")
            if stamps and t - stamps[-1] < 0.03:
                continue
            stamps.append(t)
            frames.append(cv.resize(im, (48, 80), interpolation=cv.INTER_AREA))
    finally:
        v.release()
    if not frames:
        raise ValueError("Sin imágenes legibles")
    return np.asarray(stamps), np.stack(frames)


@lru_cache(maxsize=1)
def nets():
    import torch
    from inferir67 import load

    torch.set_num_threads(1)
    return [load(i, device="cpu") for i in range(3)]


def refine(t, x, start):
    """Primer movimiento sostenido que converge hacia la imagen descubierta."""
    from reposo69 import energy

    span = (t >= start - 0.66) & (t <= start + 0.60)
    u = t[span]
    a = x[span].astype("f")
    stable = u <= start - 0.25
    exposed = u >= start + 0.30
    if stable.sum() < 3 or exposed.sum() < 3:
        return None
    pre = np.median(a[stable], 0)
    after = np.median(a[exposed], 0)
    delta = a - pre
    axis = after - pre
    axis -= axis.mean((0, 1), keepdims=True)
    amplitude = float(energy(axis[None])[0])
    if amplitude < 6.0:
        return None
    change = energy(delta)
    step = np.r_[0.0, energy(np.diff(a, axis=0))]
    threshold = max(2.5, 0.10 * amplitude, 2.2 * np.median(step[stable]))
    gate = max(2.5, 0.08 * amplitude, 1.5 * np.max(change[stable]))
    progress = (delta * axis).sum((1, 2, 3)) / np.square(axis).sum()
    for i in np.flatnonzero(
        (u > start - 0.25) & (u <= start + 0.21) & (step > threshold) & (change > gate)
    ):
        if (
            i
            and change[i + 1] > gate
            and np.max(progress[(u > u[i]) & (u <= u[i] + 0.4)]) > 0.20
        ):
            return float(u[i - 1]), float(u[i])
    return None


def inspect(t, x):
    """No usa el tiempo real de liberación ni el desenlace del simulador."""
    from inferir67 import run
    from reposo69 import at
    from trayectoria67 import onset

    if (
        t.ndim != 1
        or not len(t)
        or x.shape != (len(t), 80, 48, 3)
        or x.dtype != np.uint8
    ):
        raise ValueError("Secuencia inválida")
    if not np.all(np.isfinite(t)) or np.any(np.diff(t) <= 0):
        raise ValueError("Reloj inválido")
    t = t - t[0]
    result = {
        "estado": "sin retirada",
        "retirada_s": None,
        "posterior_s": None,
        "t90_s": None,
        "duracion_s": round(float(t[-1]), 4),
        "seguimiento": False,
        "apoyo_final": False,
    }
    if t[-1] < 1.25:
        return dict(result, estado="demasiado breve")
    if np.max(np.diff(t)) > 0.085:
        return dict(result, estado="cuadros ausentes")
    # Rejilla a cuatro cuadros por segundo, únicamente dentro del segmento observado.
    ids = at(t, np.arange(0, t[-1] + 1e-7, 0.25))
    u = t[ids]
    zz, qq = run(nets(), x[ids][None])
    z, q = zz[0], qq[0]
    start, j = onset(q, z, u)
    if start is None:
        return result
    # El cambio debe ir desde oclusión a exposición en las mismas zonas.
    seen = np.median(z[:, :, :, 2], axis=(0, 2))
    k = j - 3
    before = seen[max(k - 3, 0) : k]
    if np.sum(before < 0.45) < 2 or np.sum(seen[k : k + 3] > 0.65) < 2:
        return dict(result, estado="exposición ambigua")
    native = refine(t, x, start)
    if native is None:
        return dict(result, estado="movimiento sin confirmar")
    release, changed = native
    result.update(
        retirada_s=round(release, 5),
        posterior_s=round(float(t[-1] - release), 5),
        primer_cambio_s=round(changed, 5),
        transicion_red_s=round(start, 5),
    )
    # No confundir el primer movimiento con una observación fiable del pulpejo.
    idx = np.flatnonzero(u >= release + 0.45)
    result["visibles"] = int((seen[idx] > 0.65).sum())
    result["observaciones"] = len(idx)
    if len(idx) < 3:
        return dict(result, estado="ventana visible breve")
    xy = np.median(z[:, idx, :, :2], axis=(0, 2))
    motion = float(np.max(np.linalg.norm(np.diff(xy, axis=0), axis=1)))
    result["salto_px"] = round(motion, 3)
    if result["visibles"] < 0.85 * len(idx) or min(seen[idx][-2:]) < 0.65 or motion > 5:
        return dict(result, estado="seguimiento incierto")
    result["seguimiento"] = True
    # Puntuación exploratoria de las redes 67, sin calibración clínica.
    # Se requieren tres muestras consecutivas concordantes hacia el final.
    last = idx[-3:]
    local = np.median(z[:, last, :, 7], axis=2)
    residual = np.median(z[:, last, :, 3], axis=2)
    result["apoyo_final"] = bool(
        np.all(q[:, last, 1] > 0.90) and np.all(local > 0.8) and np.all(residual < 0.10)
    )
    return dict(
        result,
        estado="apoyo de color sin T90 confirmado"
        if result["apoyo_final"]
        else "final sin confirmar",
    )


def analyze(path):
    return inspect(*read(path))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", type=Path, required=True)
    args = ap.parse_args()
    try:
        print(json.dumps(analyze(args.video), ensure_ascii=False, allow_nan=False))
    except (ValueError, cv.error):
        ap.exit(
            2,
            "No se pudo analizar el recorte. Verifica el formato, la duración y los tiempos de cuadro.\n",
        )
