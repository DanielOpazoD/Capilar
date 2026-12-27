"""Cambios de dirección y forma en una única exposición, antes y después del cruce estimado."""

import numpy as np
from dominio596 import XY

# Proyección de la luz periférica (constante y dos pendientes).
BASIS = np.column_stack((np.ones(21), XY))
PREDICT = BASIS[:13] @ np.linalg.pinv(BASIS[13:])


def spatial(z):
    if z.ndim != 4 or z.shape[1:] != (121, 21, 3):
        raise ValueError("Se esperan tres canales, 13 zonas y ocho testigos")
    a = z.astype(np.float64)
    p = a[:, :, :13] - PREDICT @ a[:, :, 13:]
    p -= p[:, :20].mean(1, keepdims=True)
    start = p[:, 20:23].mean(1, keepdims=True)
    # Separar cambio global, cambio de tono y gradiente interno; en el
    # último eje se conserva el desacuerdo con el patrón de la compresión.
    ref = start.mean(2)
    avg = p.mean(2)
    rel = (avg * ref).sum(-1, keepdims=True) / np.maximum(
        0.01, (ref * ref).sum(-1, keepdims=True)
    )
    perpendicular = avg - rel * ref
    scatter = p - avg[:, :, None] - rel[:, :, None] * (start - ref[:, :, None])
    gradient = (XY[:13].T @ scatter) / 3.0
    series = [rel, perpendicular, gradient.reshape(len(p), 121, 6)]
    out = []
    for v in series:
        noise = np.sqrt(
            np.mean(np.diff(v[:, :20], axis=1) ** 2, axis=1, keepdims=True) + 1e-6
        )
        y = v[:, 20:] / noise
        for scale in (3, 8):
            step = y[:, 2 * scale :] + y[:, : -2 * scale] - 2 * y[:, scale:-scale]
            energy = np.mean(step**2, axis=-1)
            out.extend(
                [
                    np.mean(energy[:, j:k], axis=1)
                    for j, k in ((0, 22), (22, 55), (55, None))
                ]
            )
            out.append(np.max(energy[:, 22:], axis=1))
        tail = y[:, 86:].mean(1)
        peak = y[:, :3].mean(1)
        out.extend(
            [
                np.linalg.norm(r, axis=1)
                for r in (tail, peak, tail - y[:, 65:75].mean(1))
            ]
        )
        out.extend(
            [
                np.sqrt(np.mean(v[:, i:j] ** 2, axis=(1, 2)))
                for i, j in ((0, 20), (20, 23), (50, 70), (100, 121))
            ]
        )
    out.extend(
        [
            np.sqrt(np.mean(scatter[:, i:j] ** 2, axis=(1, 2, 3)))
            for i, j in ((0, 20), (20, 23), (50, 70), (100, 121))
        ]
    )
    return np.column_stack(out)


def run(bank):
    from banco644 import WORK, blocks

    x = np.vstack([spatial(z) for z, _, _ in blocks(bank)])
    path = WORK / (bank + "_spatial.npy")
    tmp = path.with_suffix(".tmp.npy")
    np.save(tmp, x)
    tmp.replace(path)
    print(bank, len(x), flush=True)


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run, sys.argv[1:]))
