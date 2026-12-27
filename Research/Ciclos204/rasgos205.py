"""Identificabilidad del color con dos referencias y retirada sucesiva de cada zona."""

import numpy as np


def describe(x):
    n = len(x)
    refs = x[:, :, :14].reshape(n, 38, 2, 7).astype(float)
    sites = x[:, :, 14:66].reshape(n, 38, 13, 4).astype(float)
    grad = x[:, :, 66:].reshape(n, 38, 13, 2).astype(float)
    rg = sites[..., 1] - sites[..., 0]
    lamps = refs[..., 1] - refs[..., 0]
    # Descomposición temporal en subespacio de iluminación y residuo.
    basis = lamps - lamps.mean(1, keepdims=True)
    tr = basis.transpose(0, 2, 1)
    coef = np.linalg.solve(
        tr @ basis + 0.01 * np.eye(2), tr @ (rg - rg.mean(1, keepdims=True))
    )
    orth = rg - basis @ coef
    keep = orth.var(1).sum(1) / rg.var(1).sum(1).clip(0.001)
    # Medir el contraste contra una referencia más estable por ventana.
    w = (0.15 + refs[..., 6].clip(0, 1)) / (0.04 + abs(refs[..., 3:6]).mean(3))
    lum = (lamps * w).sum(2) / w.sum(2)
    color = rg - lum[:, :, None]
    quality = (0.10 + sites[..., 3].clip(0, 1)) / (
        0.05 + np.linalg.norm(grad, axis=3) * 8
    )
    base = color[:, :3].mean(1)
    # Proyección sobre la zona blanqueada inicial sin normalizar por el último cuadro.
    num = color * base[:, None] * quality
    den = base[:, None] ** 2 * quality
    series = (num.sum(2, keepdims=True) - num) / (den.sum(2, keepdims=True) - den).clip(
        0.01
    )
    crossing = (series[:, :-1] < 0.10) & (series[:, 1:] < 0.10)
    dates = np.where(crossing.any(1), 0.50 + 0.25 * crossing.argmax(1), 10.0)
    spread = dates.std(1)
    med = np.median(dates, 1)
    retained = np.mean(dates < 10.0, 1)
    signal = color.mean(2)
    slope = np.diff(color[:, -7:], axis=1)
    glint = grad[:, -6:].mean(1)
    tails = series[:, -5:].mean(1)
    # Ningún descriptor se utiliza directamente como T90 de salida.
    features = np.column_stack(
        [
            keep,
            orth.std(1).mean(1),
            spread,
            med,
            retained,
            np.abs(dates - med[:, None]).mean(1),
            tails.std(1),
            np.median(tails, 1),
            signal[:, -5:].mean(1),
            signal[:, :4].max(1),
            signal[:, -5:].std(1),
            (slope < 0).mean((1, 2)),
            slope.mean((1, 2)),
            slope.std((1, 2)),
            np.linalg.norm(glint, axis=2).mean(1),
            np.abs(np.diff(grad[:, -6:], axis=1)).mean((1, 2, 3)),
            np.abs(lamps[:, :, 0] - lamps[:, :, 1]).mean(1),
            np.abs(lamps[:, -5:, 0] - lamps[:, -5:, 1]).mean(1),
        ]
    )
    assert np.isfinite(features).all()
    return features


if __name__ == "__main__":
    from rutas204 import A, U, DEV
    from datos186 import transform

    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            z = describe(transform(f["x"]))
            np.savez(U / f"spatial{k}.npz", keys=f["keys"], z=z)
            print(k, z.shape)
