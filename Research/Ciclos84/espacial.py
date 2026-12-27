"""Medir cinco coordenadas de color y la fiabilidad de registro por zona."""

import numpy as np


def expand(x, rgb):
    color = rgb[..., :3].astype("f")
    delta = color[:, 1:] - color[:, :1]
    correction = 0.3 * delta[:, :, 13:14] + 0.7 * delta[:, :, 14:]
    optical = np.log((color[:, 1:] + 8) / (color[:, :1] + 8))
    local = optical[:, :, :13] - 0.3 * optical[:, :, 13:14] - 0.7 * optical[:, :, 14:]
    green = local[..., 1] - local[..., 0]
    blue = local[..., 2] - local[..., 0]
    d = delta[:, :, :13] - correction
    init = d[:, :3].mean(1, keepdims=True)
    scale = (init * d).sum(-1) / (25 + (init * init).sum(-1))
    gradient = green - green.mean(2, keepdims=True)
    blocks = np.stack(
        [
            green * 9,
            blue * 9,
            d.mean(-1) / 8,
            scale,
            gradient * 16,
            rgb[:, 1:, :13, 3].astype("f"),
        ],
        -1,
    )
    return np.concatenate([x, blocks.reshape(len(x), 38, -1).clip(-6, 6)], 2).astype(
        "f"
    )
