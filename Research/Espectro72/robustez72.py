"""Repreguntar a las nueve redes si parte del cambio observado fuese ajeno al pulpejo."""

import numpy as np

from inferir72 import predict
from lotes72 import raw

MODES = ("original", "dirección", "verde", "neutra", "registro", "media dosis", "centro")


def intervene(x):
    if x.shape != (38, 13, 24):
        raise ValueError("Serie incompleta")
    # Cambio alineado con la huella inicial de esta película, sin etiqueta ni versión alternativa.
    x = x.astype("f")
    shift = (x[:6, :, :3] - x[:6, :, 6:9]).mean(0)
    global_color = np.clip(np.median(shift, axis=0), -24.0, 24.0)
    ramp = np.clip((np.linspace(0.5, 9.75, 38, dtype="f") - 5.75) / 3.25, 0, 1)
    ramp = (ramp**2 * (3.0 - 2.0 * ramp))[:, None, None]
    local = np.zeros((13, 3), "f")
    local[:5] = global_color * 0.10
    local[5:] = global_color * 0.035
    data = np.stack([x] * len(MODES))
    # Añadir de nuevo la fracción que podría haber restado una deriva local de la cámara.
    for i, color in [
        (1, 0.10 * global_color),
        (2, np.array([0.0, 1.0, 0.0])),
        (3, np.ones(3)),
        (5, 0.05 * global_color),
        (6, local),
    ]:
        for j in (0, 9):
            data[i, :, :, j : j + 3] += ramp * color
    data[4, :, :, :3] = 0.5 * (x[:, :, :3] + x[:, :, 9:12])
    return data.astype("e")


def summarize(batch):
    z = np.array([h["z"] for h in batch])
    t = np.array([h["t"] for h in batch])
    d = np.array([h["d"] for h in batch])
    a = 0.75 * z.mean(1) + 0.25 * z.min(1)
    centers = np.median(t[:, :, :, 1], 1)
    clock = np.median(centers, 1)
    value = 0.35 * a[:, 0] + 0.25 * a[:, 1] + 0.4 * a[:, 2]
    return dict(
        views=a.tolist(),
        vote=value.tolist(),
        times=clock.tolist(),
        upper=np.median(d[:, :, :, 2], 1).tolist(),
        remaining=np.median(d[:, :, :, 1], 1).tolist(),
        width=np.ptp(centers, axis=1).tolist(),
    )


def compute(nets, observations):
    out = {}
    for i in range(0, len(observations), 6):
        part = observations[i : i + 6]
        y = predict(nets, np.concatenate([intervene(x) for _, x in part]))
        for j, (k, _) in enumerate(part):
            out[k] = summarize(y[j * len(MODES) : (j + 1) * len(MODES)])
    return out


def load_inputs(name, keys):
    with np.load(raw(name), allow_pickle=False) as f:
        result = [(str(k), x) for k, x in zip(f["keys"], f["x"], strict=True) if k in keys]
    assert len(result) == len(keys)
    return result
