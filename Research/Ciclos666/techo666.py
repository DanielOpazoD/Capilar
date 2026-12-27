"""Presupuesto de errores de 663C sobre las simulaciones cerradas de 664 y 665.

Ejecutar con Python y NumPy desde el repositorio. Requiere las predicciones y
matrices archivadas de build/ciclos660. No reconstruye imágenes, entrena modelos
ni exporta umbrales de lectura. Genera build/ciclos666/Techo666.csv.

Cada fila es una población de exposiciones. Las tres cámaras comparten familia.
Las franjas 6–8 y 7,5–8 se solapan. Las columnas de primer rechazo corresponden
a una descomposición ordenada y dependen de ese orden. Los techos con oráculo
usan la verdad del simulador y conservan todas las decisiones actuales. Solo
cuentan nuevos tiempos de 661 que ya acertarían por debajo de medio segundo.
Las columnas de riesgo son controles y pendientes que hoy no reciben una
cifra y la recibirían al aceptar todo reloj 661 dentro de ventana en esa
etapa. Los techos por margen son retrospectivos, restringidos a un único
orden fijo y optimistas. No son resultados independientes de un lector.
"""

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "build" / "ciclos660"
DEST = ROOT / "build" / "ciclos666" / "Techo666.csv"
CAMERAS = ("base", "tono", "deriva")


def read_bank(name, rows, criterion):
    with np.load(WORK / f"{name}_ref.npz") as ref:
        x = ref["f"]
        # Columnas de confianza601.passive y extraer602.original. La reproducción
        # exacta de la máscara detecta desviaciones al usar sus datos float32.
        signal = (
            ref["valid"] & (x[:, 28] > 0.18) & (x[:, 14] > np.log1p(4)) & (x[:, 26] > 0)
        )
        window = (ref["net"] > 0) & (ref["net"] <= 8)
        margin = x[:, 12] > np.arcsinh(criterion["margen"])
        low_error = ref["err"] < criterion["maximo"]
        base = ref["base"]
        np.testing.assert_array_equal(signal & window & margin & low_error, base)
    with np.load(WORK / f"{name}_607.npz") as legacy:
        entry = legacy["valid"]
        np.testing.assert_array_equal(
            base & (legacy["t"] > 0) & (legacy["t"] <= 8), entry
        )
    with np.load(WORK / f"{name}_661.npz") as nets:
        clock = nets["t"]
        proposal = nets["ok"] & (clock > 0) & (clock <= 8)
        # Orden unidimensional de un experto de tejido y uno de recuperación.
        score = np.minimum(nets["tissueMin"], nets["full"])
    meta = json.loads((WORK / f"{name}.json").read_bytes())
    for pred, row in zip(rows, meta, strict=True):
        if (
            pred["id"] != row["id"]
            or pred["origen"] != row["origen"]
            or pred["caso"] != row["caso"]
            or (float(pred["T90"]) if pred["T90"] else None) != row["verdad"]
        ):
            raise ValueError(f"Orden incompatible en {name}")
    truth = np.array([r["verdad"] or np.nan for r in meta])
    estimate = np.array([float(r["663C"] or "nan") for r in rows])
    general = np.array([r["origen"] == "general" for r in meta])
    pending = np.array([r["caso"] == "pendiente" for r in meta])
    read = np.isfinite(estimate)
    if np.any(read & ~entry) or not np.isfinite(score[proposal]).all():
        raise ValueError("Entrada o cabeza de clasificación incompatible")
    return {
        "general": general,
        "camera": np.full(len(rows), name[4:]),
        "truth": truth,
        "pending": pending,
        "read": read,
        "correct": abs(estimate - truth) < 0.5,
        "signal": signal,
        "timely": signal & window,
        "margin": signal & window & margin,
        "base": base,
        "entry": entry,
        "proposal": proposal & ~read,
        "would_hit": abs(clock - truth) < 0.5,
        "score": score,
    }


def dataset():
    criterion = json.loads((ROOT / "Research/Ciclos596/Criterio598.json").read_bytes())
    if criterion["fisica"] != 0:
        raise ValueError("El criterio 598 cambió")
    banks = {}
    for cycle in (664, 665):
        with (WORK / f"Predicciones{cycle}.csv").open(newline="") as stream:
            for row in csv.DictReader(stream):
                banks.setdefault(row["replica"] + row["condicion"], []).append(row)
    expected = {p + c for p in ("e664", "f664", "g665", "h665") for c in CAMERAS}
    if set(banks) != expected or any(len(v) != 16384 for v in banks.values()):
        raise ValueError("Serie incompleta")
    parts = [read_bank(name, rows, criterion) for name, rows in banks.items()]
    return {k: np.concatenate([r[k] for r in parts]) for k in parts[0]}


def summarize(data):
    truth = data["truth"]
    arrival = np.isfinite(truth)
    read, hit, entry = data["read"], data["correct"], data["entry"]
    late = data["pending"]
    control = ~arrival & ~late
    strata = {
        "todas": arrival,
        "6_a_8": truth >= 6,
        "7_5_a_8": truth >= 7.5,
        "control": control,
        "pendiente": late,
    }
    before = data["proposal"] & ~entry
    after = data["proposal"] & entry
    # Techo para el orden fijo, sin nuevos controles ni anticipaciones en
    # ninguna de las 12 series. Se analiza cada etapa por separado. No se
    # selecciona por cámara, duración o identidad. Nunca se publica el corte.
    score = data["score"]
    top = np.zeros_like(arrival)
    for gate in (before, after):
        top |= gate & (score > score[gate & ~arrival].max())
    if (top & ~arrival).any():
        raise ValueError("Una recuperación aparente superó el máximo de controles")
    for source, population in (
        ("general", data["general"]),
        ("total", np.ones_like(read)),
    ):
        for cam in ("conjunto", *CAMERAS):
            group = (
                population
                if cam == "conjunto"
                else population & (data["camera"] == cam)
            )
            for band, subset in strata.items():
                mask = group & subset

                def n(v, selected=mask):
                    return int(np.count_nonzero(v & selected))

                total = int(mask.sum())
                out = {
                    "grupo": source,
                    "camara": cam,
                    "tramo": band,
                    "tomas": total,
                    "falla_senal": n(~data["signal"]),
                    "falla_reloj598": n(data["signal"] & ~data["timely"]),
                    "falla_margen598": n(data["timely"] & ~data["margin"]),
                    "falla_error598": n(data["margin"] & ~data["base"]),
                    "falla_reloj607": n(data["base"] & ~entry),
                    "sin_entrada": n(~entry),
                    "entran": n(entry),
                    "abstencion_posterior": n(entry & ~read),
                    "cifras663C": n(read),
                    "propuesta661_antes": n(before),
                    "propuesta661_despues": n(after),
                }
                if n(~entry) + n(entry & ~read) + n(read) != total:
                    raise ValueError("El presupuesto no cierra")
                metrics = {
                    "aciertos663C": n(hit),
                    "errores663C": n(read & ~hit),
                    "cobertura_pct": 100 * n(read) / total,
                    "techo_entrada_pct": 100 * n(entry) / total,
                    "aciertos661_antes": n(before & data["would_hit"]),
                    "aciertos661_despues": n(after & data["would_hit"]),
                    "techo_oraculo_post_pct": 100
                    * (n(read) + n(after & data["would_hit"]))
                    / total,
                    "techo_oraculo_ambos_pct": 100
                    * (n(read) + n(data["proposal"] & data["would_hit"]))
                    / total,
                    "nuevas_margen_fijo": n(top),
                    "aciertos_nuevas_margen_fijo": n(top & data["would_hit"]),
                }
                if band in ("control", "pendiente"):
                    metrics = dict.fromkeys(metrics)
                yield {**out, **metrics}


def main():
    rows = list(summarize(dataset()))
    DEST.parent.mkdir(exist_ok=True, parents=True)
    with DEST.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
