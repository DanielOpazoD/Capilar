"""Dos luces virtuales sobre la misma toma, solo para consultar al profesor 588B."""

import numpy as np
from banco584 import CODE, WEIGHTS
from observacion576 import features

T = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1


def _decode(inc, raw_ok, rgb):
    """Contrato de 584. Medianas de reposo propias de cada sitio y de cada fuente."""
    logs = np.log(np.maximum(inc, 0.01))
    chrom = logs[..., 1] - logs[..., 0]
    chrom -= np.median(chrom[:, :20], axis=1, keepdims=True)
    ring = chrom[:, :, 1:]
    measure = chrom[:, :, 0] - np.median(ring, axis=2)
    ok = raw_ok & (inc.min((2, 3, 4)) > 4)
    light = np.empty((8, 101, 12), dtype="f")
    light[:, :, 0] = -rgb[:, :, 55] / 22
    light[:, :, 1:3] = measure[:, 20:]
    light[:, :, 3] = rgb[:, :, 23] / 22
    light[:, :, 4:6] = ring[:, 20:].std(2)
    light[:, :, 6] = rgb[:, :, 51] / 22
    light[:, :, 7:9] = measure[:, :20].std(1, keepdims=True)
    light[:, :, 9] = rgb[:, :, 39]
    light[:, :, 10:12] = ok[:, 20:, None] & ok[:, :20].all(1)[:, None, None]
    lum = logs.mean(-1)
    lum -= np.median(lum[:, :20], axis=1, keepdims=True)
    ref = np.median(lum[:, 20:, 1:], 2)
    bright = np.concatenate([lum[:, 20:, 0] - ref, ref], axis=2).astype("f")
    return light, bright


def active(seed, cases):
    """Recibe ocho intervenciones, sin consultar su nombre, duración ni posición.

    El simulador necesita la recuperación tisular latente de cada intervención.
    Una serie latente totalmente nula codifica ausencia de blanqueamiento.
    No pasar ningún resultado de esta función al lector pasivo.
    """
    if len(cases) != 8:
        raise ValueError("Se requieren ocho intervenciones")
    level = np.asarray([a[2] for a in cases], dtype=float)
    if (
        level.shape != (8, 101)
        or not np.isfinite(level).all()
        or np.any((level < 0) | (level > 1))
    ):
        raise ValueError("Recuperación latente inválida")
    rgb = np.stack([features(*a[3:6]) for a in cases])
    # Radiancias R y G representativas en un parche central y tres testigos.
    z = np.asarray([a[3] for a in cases], dtype=float)
    if z.shape != (8, 121, 21, 3) or not np.isfinite(z).all():
        raise ValueError("Color incompleto")
    z = (z - np.median(z[:, :14], axis=1, keepdims=True)) / 22
    sites = np.concatenate(
        [z[:, :, :13].mean(2, keepdims=True), z[:, :, [13, 16, 19]]], 2
    )
    ambient = np.stack([sites[..., 0] + sites[..., 2], sites[..., 2]], axis=-1)
    center = sites[:, :, 0] - np.median(sites[:, :, 1:], axis=2)
    # Amplitud aproximada antes de resolver la cola, sin consultar el T90.
    amp = (-center[:, 20, 0]).clip(0.009, 0.095)
    deficit = np.pad((1 - level) * (level.max(1, keepdims=True) > 0), ((0, 0), (20, 0)))
    rng = np.random.default_rng([596, int(seed)])
    un = rng.uniform
    shape = (1, 121, 1, 1, 1)
    drift = np.sin(un(0.65, 3.5) * T + un(0, 6.28)).reshape(shape)
    # La respuesta común a cada luz depende del mismo tejido. Una fracción
    # de la variación ambiental local también afecta a cada lóbulo activo.
    g = un(0.08, 0.38)
    tissue = np.zeros_like(ambient)
    tissue[:, :, 0] = (deficit * amp[:, None])[:, :, None] * np.array([g, 1 + g])
    nuisance = ambient - tissue
    # Incluye sombras sobre una sola fuente y, con menor frecuencia, sobre ambas.
    coupling = un(0.01, 0.16, (1, 1, 1, 2, 1))
    mode = rng.random()
    if mode < 0.22:
        coupling[:, :, :, rng.integers(2)] = un(0.38, 0.9)
    elif mode < 0.33:
        coupling[:] = un(0.43, 0.99, (1, 1, 1, 2, 1))
    effect = (
        tissue[:, :, :, None, :] * un(0.966, 1.034, (1, 1, 1, 2, 1))
        + coupling * nuisance[:, :, :, None, :]
    )
    effect += drift * un(-0.015, 0.015, (1, 1, 1, 2, 2))
    phase = un(0.6, 3.2) * T.reshape(shape) + un(0, 6.28, (1, 1, 4, 2, 2))
    effect += np.sin(phase) * un(0.00003, 0.00065)
    if rng.random() < 0.19:
        effect[:, :, rng.integers(1, 4)] += drift[:, :, 0] * un(
            -0.019, 0.019, (1, 1, 2, 2)
        )
    pose = np.asarray([a[5] for a in cases])
    if pose.shape != (8, 121, 2):
        raise ValueError("Giro inválido")
    good = np.isfinite(pose).all((1, 2))
    pose = np.where(good[:, None, None], pose, 0)
    pose = pose - pose[:, :14].mean(1, keepdims=True)
    angle = np.deg2rad(pose) @ un(-1, 1, 2)
    effect += angle[:, :, None, None, None] * un(-0.31, 0.31, (1, 1, 4, 2, 2))
    # Los ocho pasos ocurren en el mismo instante ideal. Ruido y movimiento
    # permanecen emparejados entre las variantes de una familia.
    surface = un(76, 128, (1, 1, 4, 2))
    active_light = (
        surface[:, :, :, None, :] * un(0.21, 0.36, (1, 1, 4, 2, 2)) * np.exp(effect)
    )
    raw = (surface * np.exp(ambient))[:, :, None] + np.einsum(
        "kt,bnskc->bntsc", CODE, active_light
    )
    gain = (
        1
        + un(-0.04, 0.04) * drift
        + rng.normal(0, un(0.00007, 0.00038), (1, 121, 8, 1, 2))
    )
    raw *= gain + (np.arange(8) - 3.5)[None, None, :, None, None] * un(-0.0007, 0.0007)
    raw += rng.normal(0, un(0.009, 0.060), (1, 121, 8, 4, 2))
    top = un(236, 280)
    ok = ((raw < top) & (raw > 1)).all((2, 3, 4))
    inc = np.einsum("kt,bntsc->bnskc", WEIGHTS, np.clip(raw, 1, top))
    return _decode(inc, ok, rgb)
