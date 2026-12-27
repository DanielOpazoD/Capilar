"""Experimento de reflectancia diferencial con dos iluminadores codificados hipotéticos."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco576 import family
from observacion576 import features

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos584"
BLOCKS = {
    "entrena": (5840000, 3072),
    "verifica": (5844000, 320),
    "desarrollo": (5845000, 400),
    "calibra": (5846000, 400),
    "nuevo": (5847000, 640),
    "adverso": (5848000, 640),
}
NAMES = [
    "llega",
    "detenida",
    "aditiva",
    "lateralA",
    "lateralB",
    "doble",
    "mixta",
    "pendiente",
]
CODE = np.array([[0, 1, 1, 0, 0, 1, 1, 0], [0, 0, 1, 1, 1, 1, 0, 0]], float)
WEIGHTS = (CODE - 0.5) / 2
assert np.allclose(WEIGHTS @ CODE.T, np.eye(2)) and np.allclose(
    WEIGHTS @ np.arange(8), 0
)


def paired(task):
    seed, name = task
    rng = np.random.default_rng([584, seed])
    un = rng.uniform
    train = name in ("entrena", "verifica")
    hard = name in ("adverso", "desarrollo") or (train and rng.random() < 0.32)
    casos = {k: a for k, *a in family(seed, shift=hard)}
    orig = casos["llega"]
    d, p = orig[:2]

    def visible(k):
        return features(*casos[k][2:])

    plain = visible("llega")
    rgb = np.broadcast_to(plain, (8, 101, 60)).copy()
    rgb[1] = visible("detenida")
    rgb[7] = visible("pendiente")
    # La extensión sobre el anillo permite aislar únicamente para el render la amplitud central.
    amp = -(casos["extendida"][2] - orig[2])[20, 13:, 0].mean() / 22
    level = np.stack(
        [
            p,
            casos["detenida"][1],
            np.zeros(101),
            np.zeros(101),
            np.zeros(101),
            np.zeros(101),
            np.minimum(p, un(0.80, 0.8998)),
            casos["pendiente"][1],
        ]
    )
    assert level[0, 80] >= 0.90 and np.max(level[1:, 80]) < 0.90
    deficit = 1 - level
    deficit[2:6] = 0  # tejido sin compresión efectiva
    ambient = np.broadcast_to(1 - p, (8, 101)).copy()
    ambient[[1, 7]] = deficit[[1, 7]]
    leak = un(0.48, 1.03)
    coupling = np.array(
        [
            [0, 0],
            [0, 0],
            [0, 0],
            [leak, un(0, 0.18)],
            [un(0, 0.18), leak],
            un(0.16, 0.83, 2),
            un(0, 0.28, 2),
            [0, 0],
        ]
    )
    # La geometría puede atenuar ambas vías. No incluye una copia imposible en entrenamiento.
    active = (
        deficit[:, :, None] + (ambient - deficit)[:, :, None] * coupling[:, None, :]
    )

    def before(x):
        return np.pad(x, [(0, 0), (20, 0)] + [(0, 0)] * (x.ndim - 2))

    steps = 121
    t = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1
    pulse = un(0.8, 4) * t + un(0, 6)
    drift = np.sin(pulse)
    # Tres testigos periféricos más el tejido. Dos bandas por punto.
    surface = un(76, 132, (1, 1, 4, 2))
    boost = un(0.20, 0.38, (1, 1, 4, 2, 2))
    factor = un(0.09, 0.33)
    spectral = np.array([factor, 1 + factor]) * amp
    base = np.zeros((8, steps, 4, 2))
    base[:, :, 0] = before(ambient)[:, :, None] * spectral
    add = np.zeros((8, steps, 4, 2, 2))
    add[:, :, 0] = (
        before(active)[:, :, :, None] * spectral * un(0.96, 1.04, (1, 1, 2, 1))
    )
    # Errores ópticos compartidos dentro de la familia, independientes de la causa.
    add += drift[None, :, None, None, None] * un(-0.018, 0.018, (1, 1, 1, 2, 2))
    add += np.sin(
        un(0.6, 3.2) * t[None, :, None, None, None] + un(0, 6, (1, 1, 4, 2, 2))
    ) * un(0.00004, 0.0011 if hard else 0.00042)
    if rng.random() < (0.36 if hard else 0.13):
        add[:, :, rng.integers(1, 4)] += drift[None, :, None, None] * un(
            -0.024, 0.024, (1, 1, 2, 2)
        )
    # Simular ocho lecturas lineales por bloque y demodular. La suma de los códigos y
    # el producto con una deriva lineal son cero después de retirar la componente continua.
    illumination = boost * np.exp(add) * surface[:, :, :, None, :]
    light = surface * np.exp(base)
    noise = un(0.009, 0.087 if hard else 0.055)
    gain = (
        1
        + un(-0.04, 0.04) * drift[None, :, None, None, None]
        + rng.normal(0, 0.0006 if hard else 0.00016, (1, steps, 8, 1, 2))
    )
    subtime = np.arange(8) - 3.5
    raw = light[:, :, None] + np.einsum("kt,bnskc->bntsc", CODE, illumination)
    raw *= gain + subtime[None, None, :, None, None] * un(-0.0007, 0.0007)
    raw += rng.normal(0, noise, (1, steps, 8, 4, 2))
    top = un(235, 290)
    sat = (raw >= top).any((2, 3, 4))
    inc = np.einsum("kt,bntsc->bnskc", WEIGHTS, np.clip(raw, 1, top))
    chrom = np.log(np.maximum(inc[..., 1], 0.01) / np.maximum(inc[..., 0], 0.01))
    chrom -= np.median(chrom[:, :20], axis=1, keepdims=True)
    witnesses = chrom[:, :, 1:]
    dispersion = witnesses.std(2)
    measure = chrom[:, :, 0] - np.median(witnesses, axis=2)
    ok = (~sat) & (inc.min((2, 3, 4)) > 4)
    if rng.random() < 0.012:
        ok[:, rng.integers(21, steps)] = False
    data = np.empty((8, 101, 12), dtype="f")
    data[:, :, 0] = -rgb[:, :, 55] / 22
    data[:, :, 1:3] = measure[:, 20:]
    data[:, :, 3] = rgb[:, :, 23] / 22
    data[:, :, 4:6] = dispersion[:, 20:]
    data[:, :, 6] = rgb[:, :, 51] / 22
    data[:, :, 7:9] = measure[:, :20].std(1, keepdims=True)
    data[:, :, 9] = rgb[:, :, 39]
    data[:, :, 10:12] = ok[:, 20:, None] & ok[:, :20].all(1)[:, None, None]
    assert np.isfinite(data).all()
    lab = np.column_stack([np.arange(8) == 0, [d] + [0] * 7, level]).astype("f")
    # Para los controles sin respuesta el grado de recuperación se etiqueta como cero.
    if train:
        return data, lab
    rows = [
        {
            "id": f"{seed}.{j}",
            "grupo": seed,
            "caso": k,
            "verdad": (d if j == 0 else None),
            "reposo": bool((seed // 8) % 2),
        }
        for j, k in enumerate(NAMES)
    ]
    lum = np.log(np.maximum(inc, 0.01)).mean(4)
    lum -= np.median(lum[:, :20], 1, keepdims=True)
    ref = np.median(lum[:, 20:, 1:], 2)
    brillo = np.concatenate([lum[:, 20:, 0] - ref, ref], 2).astype("f")
    return data, rgb, rows, brillo


def generate(name):
    start, n = BLOCKS[name]
    with ProcessPoolExecutor(5) as pool:
        batches = list(
            pool.map(paired, [(i, name) for i in range(start, start + n)], chunksize=6)
        )
    sets = list(zip(*batches))
    a = np.concatenate(sets[0])
    b = np.concatenate(sets[1])
    print(name, len(a), np.mean(a[:, :, 10].min(1)), flush=True)
    if name in ("entrena", "verifica"):
        return {name + "_x": np.round(a, 6), name + "_label": b}
    np.savez(
        WORK / f"{name}_x.npz",
        x=b[:, :81],
        largo=b,
        luz=a,
        brillo=np.concatenate(sets[3]),
    )
    (WORK / f"{name}_y.json").write_text(
        json.dumps([r for rows in sets[2] for r in rows], allow_nan=False)
    )


def training():
    data = {**generate("entrena"), **generate("verifica")}
    dest = WORK / "nube/banco585.npz"
    np.savez_compressed(dest, **data)
    meta = {
        "input": sha256(dest.read_bytes()).hexdigest(),
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        "seeds": BLOCKS,
        "cases": NAMES,
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    (WORK / "nube").mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        if name == "train":
            training()
        else:
            generate(name)
