"""Desglose para auditoría. Nunca se alimenta de etiquetas o de la toma control."""

import numpy as np
import torch

from inferir438 import net


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def curves(z, inp):
    from datos402 import expand, observations

    import observador441

    x = expand(observations(z, inp), z)
    padded = torch.from_numpy(np.pad(x, ((0, 0), (0, 0), (0, 22))))
    p = []
    for index in range(8, 16):
        model = net(index)
        forecast = model.generate(padded)[-1][:, :, :, :13]
        value = forecast * model.scale[36:49] + model.center[36:49]
        p.append(value.numpy())
    pred = np.median(np.mean(p, axis=0), axis=-1)
    observed = np.median(x[:, :, 36:49], axis=-1)
    seq = observador441.score(observador441.features(x), observador441.weights())

    def vector(v):
        return np.round(v.astype(float), 6).tolist()

    return [
        {
            "observed": vector(a),
            "recovery": vector(b[0]),
            "stall": vector(b[1]),
            "visible": vector(c[:, 1]),
        }
        for a, b, c in zip(observed, pred, seq, strict=True)
    ]
