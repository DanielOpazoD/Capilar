"""Experimento de demodulación de una sola luz. Solo datos sintéticos.

Seis exposiciones por bloque, un único pulso de dos exposiciones y 21 zonas.
El lector recibe un solo clip. La fase, la causa y el color ideal se reservan
para la simulación. El horizonte es 8 s con confirmación hasta los 10 s.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from intervencion666 import LABELS, XY, estimate, family, reflectance, save
from observacion576 import PLANE

WORK = Path(__file__).resolve().parents[2] / "build/ciclos667/670"
FIRST = 16_000_000
K = 1024
SLOTS = np.arange(6) - 2.5
# Proyección ortogonal que quita constante y deriva lineal dentro del bloque.
ORTH = np.eye(6) - 1 / 6 - np.outer(SLOTS, SLOTS) / (SLOTS @ SLOTS)
# escenario, ruido, amplitud de movimiento, desfase en cuadros, compensación compartida
SETTINGS = (
    ("quieta", 0.075, 0, 0, 0),
    ("movil", 0.075, 1, 0, 0),
    ("retraso_8ms", 0.075, 1, 0.5, 0),
    ("retraso_17ms", 0.075, 1, 1, 0),
    ("variable", 0.075, 1, None, 0),
    ("ruido_triple", 0.225, 1, None, 0),
    ("deslizamiento", 0.075, 1, None, 0),
    ("mitad", 0.075, 1, None, 0.5),
    ("comun", 0.075, 1, None, 1),
)
METHODS = ("666", "anillo", "anillo_reposo")


def interpolate6(x):
    """Ventanas independientes de reposo y retirada, extremos constantes."""
    prev = np.maximum(np.arange(121) - 1, 0)
    nxt = np.minimum(np.arange(121) + 1, 120)
    prev[20], nxt[19] = 20, 19
    w = SLOTS[None, None, :, None, None] / 6
    return (
        x[:, :, None]
        + (x[:, prev] - x)[:, :, None] * np.maximum(-w, 0)
        + (x[:, nxt] - x)[:, :, None] * np.maximum(w, 0)
    )


def duty(delay):
    """Fracción iluminada de cada exposición rectangular. Retardo positivo."""
    d = np.broadcast_to(delay, (121,))
    if not np.all((0 <= d) & (d <= 2)):
        raise ValueError("El pulso debe quedar dentro del bloque")
    return np.clip(1.5 - abs(SLOTS[None] - d[:, None]), 0, 1)


def synthetic(engine, seed):
    rng = np.random.default_rng([670, seed])
    scenes, ideal = family(engine, seed, rng.random() < 0.33)
    t = float(scenes[0][1])
    if not (0 < t <= 8 and max(scenes[6][2]) < 0.9 and scenes[7][2][80] < 0.9):
        raise ValueError("Triplete inválido")
    base = rng.uniform(72, 128, (21, 3))
    gain = rng.uniform(30, 65) * rng.uniform(0.91, 1.09, (21, 3))
    ambient = interpolate6((reflectance(scenes[0][3]) * base)[None])
    tissue = np.ones((3, 121, 21, 3))
    tissue[:, 20:, :13] = reflectance(ideal[[0, 6, 7]])
    drift = np.sin(np.arange(121)[:, None, None] / 8 + rng.uniform(0, 6, (1, 1, 3)))
    tilt = (XY @ rng.normal(size=2))[None, :, None]
    center = rng.uniform(-0.4, 0.4, 2)
    spot = np.exp(-np.square(XY - center).sum(1) / 0.19)[None, :, None]
    gradient = interpolate6((drift * (0.006 * tilt + 0.017 * spot))[None])
    intensity = rng.uniform(0, 0.028)
    spec = interpolate6((np.maximum(0, drift) * spot * intensity)[None])
    source = interpolate6(tissue)
    noise = rng.normal(size=ambient.shape)
    jitter = rng.uniform(0, 1.2, 121)
    # Una variación adicional rompe la estacionariedad del patrón de reposo.
    tt = np.maximum(np.arange(121) - 20, 0) / 10
    delta = 0.4 * np.column_stack((np.sin(0.8 * tt), np.sin(1.2 * tt)))
    moving = np.exp(-np.square(XY - center - delta[:, None, :]).sum(2) / 0.19)[
        ..., None
    ]
    wander = interpolate6((drift * (0.006 * tilt + 0.017 * moving))[None])
    glint = interpolate6((np.maximum(0, drift) * moving * intensity)[None])
    for name, sigma, move, shift, shared in SETTINGS:
        pulse = duty(jitter if shift is None else shift)
        light = source ** (1 - shared) * source[:1] ** shared
        if name == "deslizamiento":
            light = light * np.exp(wander) + glint
        else:
            light = light * np.exp(move * gradient) + move * spec
        raw = ambient + pulse[None, :, :, None, None] * gain * light
        frames = np.round((raw + sigma * noise) * 64) / 64
        if not np.all((frames > 0) & (frames < 255)):
            raise ValueError("Fuera del dominio lineal")
        if shared == 1 and not np.all(frames == frames[:1]):
            raise ValueError("Control común distinguible")
        yield name, t, frames


def recover(frames):
    """Mide el pulso observado en ocho referencias sin consultar la orden de luz."""
    if frames.shape != (121, 6, 21, 3) or not np.isfinite(frames).all():
        raise ValueError("Bloques incompletos")
    witness = frames[:, :, 13:].mean(axis=(2, 3))
    w = witness @ ORTH
    # Falta de modulación observable o mala condición numérica.
    if np.min(np.linalg.norm(w, axis=1)) < 5:
        return None
    raw = np.einsum("ti,tijk->tjk", w, frames) / np.sum(w * w, axis=1)[:, None, None]
    if np.min(raw) <= 0:
        return None
    x = np.log(raw)
    x -= x[:20].mean(axis=0)
    return x[:, :13] - np.einsum("ij,tjk->tik", PLANE, x[:, 13:])


def clock(x, adjust):
    """Reloj de contraste relativo. La dispersión se estima en esta misma toma."""
    if x is None:
        return np.nan, -np.inf, -np.inf
    if adjust:
        # Ajustar una única dirección espacial de iluminación en reposo.
        # Se comparan su energía y la del modo siguiente antes de proyectar.
        rest = np.moveaxis(x[:20], -1, 0).reshape(60, 13)
        _, s, v = np.linalg.svd(rest, full_matrices=False)
        if s[0] > 1.5 * s[1]:
            x = x - np.einsum("tjc,j,k->tkc", x, v[0], v[0])
    x = (x[..., [0, 2]] - x[..., 1:2]).reshape(121, -1)
    ref = x[20:22].mean(axis=0)
    power = ref @ ref
    if power < 1e-5:
        return np.nan, -np.inf, -np.inf
    raw = x @ ref / power
    y = raw[20:]
    smoothed = np.convolve(np.pad(y, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    passed = np.flatnonzero(
        (smoothed[:81] <= 0.1)
        & (
            np.convolve((smoothed <= 0.1).astype(int), np.ones(5), mode="valid")[:81]
            >= 4
        )
    )
    if not len(passed) or passed[0] == 0:
        return np.nan, -np.inf, -np.inf
    i = int(passed[0])
    t = (
        i
        - 1
        + np.clip(
            (smoothed[i - 1] - 0.1) / max(smoothed[i - 1] - smoothed[i], 1e-8), 0, 1
        )
    ) / 10
    margin = 0.1 - np.mean(y[88:])
    # Penalizar el contraste que cambia de dirección y el reposo inestable.
    # No es un intervalo de confianza ni una probabilidad.
    residual = (x[20:] - y[:, None] * ref) / np.sqrt(power)
    instability = np.std(raw[:20]) + np.mean(
        np.linalg.norm(residual[60:], axis=1)
    ) / np.sqrt(26)
    score = min(margin, 0.1 - np.mean(y[78:83])) - 1.5 * instability
    return t, margin, score


def generate(item):
    engine, seed = item
    rows = []
    for name, t, frames in synthetic(engine, seed):
        for label, clip in zip(LABELS, frames, strict=True):
            a, m = estimate(clip[:, 1:5])
            x = recover(clip)
            for method, result in zip(
                METHODS, ((a, m, m), clock(x, False), clock(x, True)), strict=True
            ):
                rows.append((engine, seed, name, label, t, method, *result))
    return rows


def calibrate(rows):
    if {r[0] for r in rows} != {"590"}:
        raise ValueError("Solo motor 590 en calibración")
    negative = [
        r for r in rows if r[3] != "llega" and r[5] == METHODS[-1] and np.isfinite(r[6])
    ]
    tested = {
        "quieta",
        "movil",
        "retraso_8ms",
        "retraso_17ms",
        "variable",
        "ruido_triple",
    }

    # Aplicar el mismo umbral a todos los tiempos, movimientos y desfases.
    def threshold(names):
        return max(r[-1] for r in negative if r[2] in names)

    path = Path(__file__).resolve().parents[1] / "Ciclos666/Margen666.json"
    return {
        "666": json.loads(path.read_text())["corte"],
        "independiente": threshold(tested),
        "mixta": threshold(tested | {"mitad"}),
    }


def paired(complete, reference, n):
    """Remuestreo pareado de tripletes enteros por su diferencia (−1, 0, 1)."""
    gains = len(complete - reference)
    losses = len(reference - complete)
    rng = np.random.default_rng(FIRST + 80_000)
    probs = np.array([losses, n - losses - gains, gains]) / n
    draws = rng.multinomial(n, probs, size=10_000)
    low, high = np.quantile(100 * (draws[:, 2] - draws[:, 0]) / n, [0.025, 0.975])
    return {
        "tripletes_ganados": gains,
        "tripletes_perdidos": losses,
        "delta_pp": round(100 * (gains - losses) / n, 3),
        "p025_pp": round(float(low), 3),
        "p975_pp": round(float(high), 3),
    }


def summarize(rows, cuts):
    results = []
    for name, *_ in SETTINGS:
        for minimal in (0, 6, 7.5):
            selected = [r for r in rows if r[2] == name and r[4] >= minimal]
            n = len(selected) // (3 * len(METHODS))
            for method, criterion in [
                ("666", "666"),
                ("anillo", "666"),
                ("anillo_reposo", "666"),
                ("anillo_reposo", "independiente"),
                ("anillo_reposo", "mixta"),
            ]:
                idx = 7 if criterion == "666" else 8
                kept = [
                    r
                    for r in selected
                    if r[5] == method and np.isfinite(r[6]) and r[idx] > cuts[criterion]
                ]
                err = {r[1]: abs(r[6] - r[4]) for r in kept if r[3] == "llega"}
                wrong = {(r[1], r[3]) for r in kept if r[3] != "llega"}
                if method == "666":
                    previous = wrong
                hits = {s for s, e in err.items() if e < 0.5}
                complete = hits - {s for s, _ in wrong}
                if method == "666":
                    reference = complete
                results.append(
                    {
                        "motor": selected[0][0],
                        "escenario": name,
                        "metodo": method,
                        "regla": criterion,
                        "minT90familia": minimal,
                        "familias": n,
                        "fechadas": len(err),
                        "sin_cifra": n - len(err),
                        "aciertos": len(hits),
                        "mae_s": round(float(np.mean(list(err.values()))), 6)
                        if err
                        else None,
                        "fp": sum(c == "mixta" for _, c in wrong),
                        "anticipaciones": sum(c == "pendiente" for _, c in wrong),
                        "fp_nuevos_666": sum(c == "mixta" for _, c in wrong - previous),
                        "anticipaciones_nuevas_666": sum(
                            c == "pendiente" for _, c in wrong - previous
                        ),
                        "tripletes_resueltos": len(complete),
                        **paired(complete, reference, n),
                    }
                )
    return results


def main(workers):
    WORK.mkdir(exist_ok=True, parents=True)
    results = []
    with ProcessPoolExecutor(workers) as pool:
        for first, engine in ((FIRST, "590"), (FIRST + 10_000, "596")):
            jobs = [(engine, seed) for seed in range(first, first + K)]
            rows = [
                row for piece in pool.map(generate, jobs, chunksize=8) for row in piece
            ]
            if engine == "590":
                cuts = calibrate(rows)
                (WORK / "Margenes670.json").write_text(
                    json.dumps(cuts, indent=2) + "\n"
                )
            results.extend(summarize(rows, cuts))
            with (WORK / f"Lecturas670-{engine}.csv").open("w", newline="") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(
                    (
                        "motor",
                        "semilla",
                        "escenario",
                        "clase",
                        "T90_familia",
                        "metodo",
                        "t",
                        "margen",
                        "puntaje",
                    )
                )
                writer.writerows(rows)
            print(engine, len(rows), cuts, flush=True)
    save(WORK / "Luz670.csv", results)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    main(p.parse_args().workers)
