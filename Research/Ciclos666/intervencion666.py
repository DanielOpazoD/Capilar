"""Prueba algebraica de observabilidad. No accede al teléfono ni modifica el lector.

La entrada pasiva de los tres miembros del grupo es idéntica por diseño. Solo
una segunda componente de luz puede aportar información distinta. Todas las
magnitudes son de un sensor lineal hipotético, en unidades arbitrarias.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from dominio596 import XY
from objetivo608 import family

WORK = Path(__file__).resolve().parents[2] / "build/ciclos666"
FIRST = 14_800_000
N = 1024
SETTINGS = ("ideal", "independiente", "movimiento", "mitad", "comun")
LABELS = ("llega", "mixta", "pendiente")
MASK = np.array([0.0, 1.0, 1.0, 0.0])
TIME = np.arange(101) / 10


def reflectance(x):
    """Cambio de señal relativa en R,G,B tras invertir el contraste de la cámara."""
    r, b, g = np.moveaxis(np.asarray(x, dtype=float), -1, 0) / 22
    return np.exp(np.stack([r + g, g, b + g], axis=-1))


def interpolate(x):
    # Cuatro muestras separadas por 1/60 s centradas en cada instante de
    # 0,1 s de la señal original. El reposo se procesa por separado.
    prev = np.concatenate([x[:, :1], x[:, :-1]], axis=1)
    nxt = np.concatenate([x[:, 1:], x[:, -1:]], axis=1)
    # No interpolar entre las dos ventanas. Durante la presión faltan
    # observaciones. Usar una extensión constante al llegar a ese borde.
    prev[:, 20] = x[:, 20]
    nxt[:, 19] = x[:, 19]
    return np.stack(
        [
            x + (prev - x) / 4,
            x + (prev - x) / 12,
            x + (nxt - x) / 12,
            x + (nxt - x) / 4,
        ],
        axis=2,
    )


def optical(scene, ideal, seed):
    rng = np.random.default_rng([666, 1, seed])
    # Solo se usa la observación pasiva de llegada para construir las tres
    # cámaras indistinguibles, incluso si la perfusión se detuvo.
    passive = reflectance(scene[0][3])
    base = rng.uniform(72, 128, (21, 3))
    gain = rng.uniform(30, 65) * rng.uniform(0.91, 1.09, (21, 3))
    ambient = passive * base
    true = np.ones((3, 121, 21, 3))
    true[:, 20:, :13] = reflectance(ideal[[0, 6, 7]])
    # Mismos parámetros y misma realización del ruido en el triplete.
    # Cada lectura se procesa sin acceso a los otros miembros.
    drift = np.sin(np.arange(121)[:, None, None] / 8 + rng.uniform(0, 6, (1, 1, 3)))
    tilt = (XY @ rng.normal(size=2))[None, :, None]
    spot = np.exp(-np.square(XY - rng.uniform(-0.4, 0.4, 2)).sum(1) / 0.19)[
        None, :, None
    ]
    gradient = drift * (0.006 * tilt + 0.017 * spot)
    spec = np.maximum(0, drift) * spot * rng.uniform(0, 0.028)
    source = interpolate(true)
    base4 = interpolate(ambient[None])
    noise = rng.normal(0, 0.075, base4.shape)
    common = np.repeat(source[:1], 3, axis=0)
    for name in SETTINGS:
        # 'mitad' y 'comun' miden cuánto cambia la respuesta si la misma
        # perturbación de la luz ambiente afecta también a la luz de prueba.
        if name == "mitad":
            exposed = np.sqrt(source * common)
        elif name == "comun":
            exposed = common
        else:
            exposed = source
        if name == "movimiento":
            exposed = exposed * np.exp(interpolate(gradient[None])) + interpolate(
                spec[None]
            )
        z = base4 + MASK[None, None, :, None, None] * gain * exposed
        if name != "ideal":
            z = np.round((z + noise) * 64) / 64
        if np.min(z) <= 0 or np.max(z) >= 255:
            raise ValueError("Captura saturada")
        if name == "comun":
            np.testing.assert_array_equal(z[0], z[1])
            np.testing.assert_array_equal(z[0], z[2])
        yield name, z


def estimate(frames):
    """Calcula una fecha y el margen respecto al 90 % en una sola secuencia."""
    if frames.shape != (121, 4, 21, 3) or not np.isfinite(frames).all():
        raise ValueError("Se necesitan exposiciones simétricas finitas")
    delta = (frames[:, 1] + frames[:, 2] - frames[:, 0] - frames[:, 3]) * 0.5
    if np.min(delta) <= 0:
        return np.nan, -np.inf
    x = np.log(delta)
    x -= x[:20].mean(axis=0)
    x = x[20:]
    # Retirar el componente común a la superficie y los testigos.
    x = x[:, :13] - x[:, 13:].mean(axis=1, keepdims=True)
    # Diferencias de log por color. No usar intensidad global.
    x = x[:, :, [0, 2]] - x[:, :, 1:2]
    ref = x[:2].mean(0)
    scale = (ref * ref).sum()
    if scale < 1e-5:
        return np.nan, -np.inf
    y = (x * ref).sum(axis=(1, 2)) / scale
    smoothed = np.convolve(np.pad(y, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    passed = np.flatnonzero(
        (smoothed[:81] <= 0.1)
        & (
            np.convolve((smoothed <= 0.1).astype(int), np.ones(5), mode="valid")[:81]
            >= 4
        )
    )
    if not len(passed) or passed[0] == 0:
        return np.nan, -np.inf
    i = int(passed[0])
    t = (
        i
        - 1
        + np.clip(
            (smoothed[i - 1] - 0.1) / max(smoothed[i - 1] - smoothed[i], 1e-8), 0, 1
        )
    ) / 10
    # Solo valores observados en la ventana disponible.
    evidence = float(0.1 - np.mean(y[88:]))
    return float(t), evidence


def generate(item):
    engine, seed = item
    shift = np.random.default_rng([666, seed]).random() < 0.33
    scenes, ideal = family(engine, seed, shift)
    t = float(scenes[0][1])
    if not (0 < t <= 8 and max(scenes[6][2]) < 0.9 and scenes[7][2][80] < 0.9):
        raise ValueError("Escena mal rotulada")
    return [
        (engine, seed, key, label, t, *estimate(clip))
        for key, clips in optical(scenes, ideal, seed)
        for label, clip in zip(LABELS, clips, strict=True)
    ]


def calibrate(rows):
    if {r[0] for r in rows} != {"590"}:
        raise ValueError("Solo calibrar con el motor 590")
    # Margen estricto por encima de cualquier control fechado en calibración.
    return max(
        [0.0]
        + [
            r[6]
            for r in rows
            if r[2] == "independiente" and r[3] != "llega" and np.isfinite(r[5])
        ]
    )


def summarize(rows, cut):
    out = []
    for key in SETTINGS:
        for minimum in (0, 6, 7.5):
            group = [r for r in rows if r[2] == key and r[4] >= minimum]
            for mode, limit in (("directo", -np.inf), ("con_margen", cut)):
                valid = [r for r in group if np.isfinite(r[5]) and r[6] > limit]
                errors = [abs(r[5] - r[4]) for r in valid if r[3] == "llega"]
                n = len(group) // 3
                out.append(
                    {
                        "motor": group[0][0],
                        "condicion": key,
                        "regla": mode,
                        "minT90familia": minimum,
                        "familias": n,
                        "fechadas": len(errors),
                        "aciertos": sum(e < 0.5 for e in errors),
                        "mae_s": np.mean(errors) if errors else None,
                        "fp_mixta": sum(r[3] == "mixta" for r in valid),
                        "anticipaciones": sum(r[3] == "pendiente" for r in valid),
                        "tripletes_resueltos": sum(
                            label == "llega" and err < 0.5 and seed not in controls
                            for label, err, seed, controls in singletons(valid)
                        ),
                    }
                )
    return out


def singletons(valid):
    negatives = {r[1] for r in valid if r[3] != "llega"}
    return [(r[3], abs(r[5] - r[4]), r[1], negatives) for r in valid]


def save(dest, rows):
    with dest.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def main(workers):
    WORK.mkdir(exist_ok=True, parents=True)
    summary = []
    with ProcessPoolExecutor(workers) as pool:
        for start, engine in ((FIRST, "590"), (FIRST + 10000, "596")):
            jobs = [(engine, seed) for seed in range(start, start + N)]
            rows = [r for block in pool.map(generate, jobs, chunksize=8) for r in block]
            if engine == "590":
                cut = calibrate(rows)
                (WORK / "Margen666.json").write_text(
                    json.dumps({"motor": engine, "familias": N, "corte": cut}, indent=2)
                    + "\n"
                )
            summary.extend(summarize(rows, cut))
            print(engine, cut, len(rows), flush=True)
            with (WORK / f"Tripletes{engine}.csv").open("w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(
                    [
                        "motor",
                        "semilla",
                        "escenario",
                        "clase",
                        "T90_familia",
                        "t",
                        "margen",
                    ]
                )
                w.writerows(rows)
    save(WORK / "Intervencion666.csv", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    main(parser.parse_args().workers)
