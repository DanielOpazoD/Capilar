"""Réplicas con captura pasiva Swift y exposiciones auxiliares hipotéticas por parche."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from nativo580 import _read, colors
from observacion576 import C, R

# Cuatro combinaciones de dos iluminadores en orden simétrico y con tiempo centrado.
CODE = np.array([[0, 1, 0, 1, 1, 0, 1, 0], [0, 0, 1, 1, 1, 1, 0, 0]], float)
WEIGHTS = (CODE - 0.5) / 2
assert np.allclose(WEIGHTS @ CODE.T, np.eye(2))
assert np.allclose(WEIGHTS @ np.arange(8), 0)
XY = np.vstack([C, R])
TIME = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1


def render(doc, trial, scene):
    # Esta función conoce el simulador. El lector solo recibe el resultado de demodular.
    rng = np.random.default_rng([588, trial["profile"]])
    un = rng.uniform
    a, b, amplitude, tint, angular, gamma, mix, scale, rate, ceiling, phase, slope = (
        scene
    )
    t = TIME[:, None]
    u, v = XY.T
    axis = 1.5 * (u * np.cos(a) + v * np.sin(a))
    depth = amplitude * (1 + 0.21 * (u * np.sin(b) + v * np.cos(b)))
    z = np.maximum(0, t) / trial["d"]
    p = 1 - 10 ** (-((1 - mix) * z**gamma + mix * z ** (2.15 - gamma * 0.45)))

    def residual(level):
        w = 1 - level - trial["lag"] * axis * level * (1 - level)
        w[:20] = 0
        w[:, 13:] = 0
        return w

    full = residual(p)
    stalled = residual(np.minimum(p, ceiling))
    shape = (len(TIME), 21, 2)
    kind = trial["kind"]
    effect = np.broadcast_to(full[:, :, None], shape).copy()
    if kind == "detenida":
        effect[:] = stalled[:, :, None]
    if kind in ("aditiva", "giro"):
        effect.fill(0)
    if kind == "sombraA":
        effect *= np.array([0.93, 0.08])
    if kind == "sombraB":
        effect *= np.array([0.07, 0.94])
    if kind == "mixta":
        effect = stalled[:, :, None] + (effect - stalled[:, :, None]) * np.array(
            [0.1, 0.34]
        )
    if kind == "contaminada":
        # Contaminación de tres de los ocho testigos. Acoplamiento espectral distinto por luz.
        offsets = (
            13 + np.where((np.arange(13, 21) + trial["profile"] - 58800) % 8 < 3)[0]
        )
        effect[20:, offsets, :] = (1 - p[20:])[:, :, None] * np.array([0.23, 0.32])
    # Medias RGB pasivas cuantificadas y rastreadas. Reconstruir el nivel bajo con
    # reflectancias de referencia sintéticas porque el JSON solo guarda diferencias.
    _, _, rgb = colors(doc)
    low = rgb[np.r_[np.arange(0, 60, 3), np.arange(120, 421, 3)]] / 22
    base = un(80, 119, (21, 2))
    ambient = base * np.exp(
        np.stack([low[:, :, 2] + low[:, :, 0], low[:, :, 2]], axis=-1)
    )
    # Fuentes laterales con direcciones y espectros diferentes. El giro mueve su patrón.
    direction = np.array([1.0, -1.0])
    factor = 1 + 0.16 * u[:, None] * direction + 0.08 * v[:, None]
    gain = base[:, None, :] * un(0.20, 0.31, (21, 2, 2)) * factor[:, :, None]
    spec = depth[:, None, None] * np.array([tint, 1.0]) * un(0.96, 1.04, (1, 2, 1))
    tilt = angular * np.sin(rate * t + b)
    if kind == "giro":
        tilt += scale * (t >= 0) * (1 - p)
    angle = 0.013 * tilt[:, :, None] * (1 + slope * axis[:, None]) * direction
    waveform = 0.006 * np.sin(t * phase + a)
    drift = waveform[:, :, None, None] * un(-1, 1, (1, 1, 2, 2))
    gradient = angle[:, :, :, None] * np.array([0.78, 1.0])
    # Un pequeño cambio espectral local sin sincronía obligatoria con el tiempo de relleno.
    local = un(0.00015, 0.001) * np.sin(
        t[:, :, None, None] * un(0.5, 3, (1, 21, 2, 2)) + un(0, 6, (1, 21, 2, 2))
    )
    lights = gain * np.exp(effect[:, :, :, None] * spec + drift + gradient + local)
    frames = ambient[:, None] + np.einsum("lt,nslc->ntsc", CODE, lights)
    # Ocho subexposiciones lineales por tiempo. La varianza es la de la media de un parche.
    noise = un(0.018, 0.081)
    common = 1 + 0.02 * np.sin(phase * t + b)
    scale = common[:, :, None, None] + rng.normal(
        0, un(0.00008, 0.00038), (121, 8, 1, 2)
    )
    frames *= scale + un(-0.00065, 0.00065) * (np.arange(8) - 3.5)[None, :, None, None]
    frames += rng.normal(0, noise, frames.shape)
    return np.round(frames * 729) / 729


def decode(frames, longer):
    """Sin acceso al escenario, la semilla, el tiempo programado o la causa."""
    dif = np.einsum("kt,ntsc->nskc", WEIGHTS, np.clip(frames, 1, 254))
    valid = (
        (frames.max((1, 2, 3)) < 254)
        & (frames.min((1, 2, 3)) > 1)
        & (dif.min((1, 2, 3)) > 4)
    )
    inc = np.log(np.maximum(0.01, dif))
    chrom = inc[:, :, :, 1] - inc[:, :, :, 0]
    chrom -= np.median(chrom[:20], 0)
    ring = chrom[:, 13:]
    measurement = chrom[:, :13].mean(1) - np.median(ring, 1)
    out = np.zeros((101, 12), dtype="f")
    out[:, 0] = -longer[:, 55] / 22
    out[:, 1:3] = measurement[20:]
    out[:, 3] = longer[:, 23] / 22
    out[:, 4:6] = ring[20:].std(1)
    out[:, 6] = longer[:, 51] / 22
    out[:, 7:9] = measurement[:20].std(0)
    out[:, 9] = longer[:, 39]
    out[:, 10:] = valid[20:, None] & valid[:20].all()
    log_mean = inc.mean(axis=-1)
    log_mean -= np.median(log_mean[:20], 0)
    witness = np.median(log_mean[:, 13:], 1)
    tissue = log_mean[:, :13].mean(1) - witness
    bright = np.concatenate([tissue, witness], 1)[20:].astype("f")
    return out, bright


def series(task):
    bank, tr, source = task
    x, z, row = _read((bank, dict(tr, file=source)))
    row["id"] = tr["file"]
    row["archivo"] = source
    if not np.isfinite(z).all():
        return x, z, np.zeros((101, 12), dtype="f"), np.zeros((101, 4), dtype="f"), row
    doc = json.loads((bank / source).read_text())
    scene = json.loads((bank / (source + ".scene")).read_text())
    obs = render(doc, tr, scene)
    data, bright = decode(obs, z)
    assert np.isfinite(data).all() and np.isfinite(bright).all()
    return x, z, data, bright, row


def export(base):
    bank = base / "camara588"
    plan = json.loads((bank / "pruebas.json").read_text())
    assert len(plan) == 328 and len({r["file"] for r in plan}) == 328
    initial = {r["profile"]: r["file"] for r in plan if r["kind"] == "llega"}
    shared = {"sombraA", "sombraB", "mixta", "copia"}
    tasks = [
        (bank, r, initial[r["profile"]] if r["kind"] in shared else r["file"])
        for r in plan
    ]
    assert len({s for _, _, s in tasks}) == 224
    with ProcessPoolExecutor(4) as pool:
        x, z, light, bright, rows = zip(
            *pool.map(series, tasks, chunksize=4), strict=True
        )
    x, z, light, bright = map(np.stack, (x, z, light, bright))
    valid = np.isfinite(x).all((1, 2))
    complete = np.isfinite(z).all((1, 2))
    assert np.array_equal(x[complete], z[complete, :81])
    assert np.all(light[~complete] == 0) and np.all(bright[~complete] == 0)
    for group in range(58800, 58832):
        ids = {r["caso"]: i for i, r in enumerate(rows) if r["grupo"] == group}
        for kind in shared & set(ids):
            i, j = ids["llega"], ids[kind]
            assert np.array_equal(z[i], z[j], equal_nan=True)
            if complete[i]:
                assert np.array_equal(light[i], light[j]) == (kind == "copia")
                assert np.array_equal(bright[i], bright[j]) == (kind == "copia")
    np.savez(base / "cuadros_x.npz", x=x, largo=z, luz=light, brillo=bright)
    (base / "cuadros_y.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    print(
        "Tomas",
        len(rows),
        "prefijos",
        valid.sum(),
        "largos",
        complete.sum(),
        "luces",
        np.sum(light[:, :, 10:].min((1, 2)) > 0),
    )


if __name__ == "__main__":
    export(Path(sys.argv[1]))
