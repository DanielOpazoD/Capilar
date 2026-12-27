"""Balance de 648S frente al lector adoptado, por etapa, origen y duración.

Mantiene cada exposición separada y mide la estabilidad de las mismas familias
en las tres exposiciones. Se ejecuta después de la adopción en 659.
"""

import csv
import json
from pathlib import Path

import numpy as np
from balance650 import stability

from banco653 import CAMERAS, WORK
from evaluar658 import BASE

SOURCES = ("general", "otrasLuces", "copias")
SEGMENTS = {"total": 0, "6-8": 6, "7.5-8": 7.5}
FIELDS = [
    ("camera", "U10"),
    ("source", "U12"),
    ("id", "i8"),
    ("variant", "U20"),
    ("case", "U12"),
    ("t", "f8"),
    ("prev", "f8"),
    ("pred", "f8"),
]


def read(work, cycle, winner):
    path = Path(work) / f"Predicciones{cycle}.csv"
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            yield (
                row["condicion"],
                row["origen"],
                int(row["grupo"]),
                row["id"],
                row["caso"],
                float(row["T90"] or "nan"),
                float(row[BASE] or "nan"),
                float(row[winner] or "nan"),
            )


def check(arr):
    if set(arr["camera"]) != set(CAMERAS) or set(arr["source"]) != set(SOURCES):
        raise ValueError("Falta una exposición u origen")
    if not np.array_equal(np.isfinite(arr["t"]), arr["case"] == "llega"):
        raise ValueError("Etiquetas temporales incompatibles")
    cells = [arr[arr["camera"] == c] for c in CAMERAS]
    first = cells[0]
    ids, counts = np.unique(first["id"], return_counts=True)
    if np.any(counts != 8) or len(np.unique(first["variant"])) != len(first):
        raise ValueError("Se repiten escenas o faltan variantes")
    for key in ("llega", "pendiente"):
        np.testing.assert_array_equal(first["id"][first["case"] == key], ids)
    for other in cells[1:]:
        for key in ("id", "source", "variant", "case", "t"):
            np.testing.assert_array_equal(first[key], other[key])
    if np.any(first["source"].reshape(-1, 8) != first["source"][::8, None]):
        raise ValueError("El origen cambia dentro de una familia")
    for key in ("t", "prev", "pred"):
        t = arr[key]
        if np.any((t <= 0) | (t > 8)):
            raise ValueError("Cifra fuera de la ventana de observación")


def stats(key, data, model, winner):
    if model not in (BASE, winner):
        raise ValueError("Se esperaba la referencia o el lector adoptado")
    target = data["t"]
    arrivals = target >= SEGMENTS[key]
    old, new = data["prev"], data["pred"]
    before, after = np.isfinite(old), np.isfinite(new)
    current = old if model == BASE else new
    emit = np.isfinite(current)
    error = abs(current - target)
    hits = error < 0.5
    common = arrivals & before & after
    gained = arrivals & emit & ~before
    lost = arrivals & before & ~emit
    measured = arrivals & emit
    n = int(arrivals.sum())
    row = {
        "lector": model,
        "tramo": key,
        "llegadas": n,
        "cifras": int(measured.sum()),
        "aciertos": int((hits & arrivals).sum()),
        "cobertura_pct": 100 * emit[arrivals].mean() if n else None,
        "aciertos_pct": 100 * hits[arrivals].mean() if n else None,
        "mae_s": error[measured].mean() if measured.any() else None,
        "comunes": int(common.sum()),
        "mae_comunes_s": error[common].mean() if common.any() else None,
        "nuevas": int(gained.sum()),
        "aciertos_nuevas": int((gained & hits).sum()),
        "retiradas": int(lost.sum()),
        "aciertos_retirados": int((lost & (abs(old - target) < 0.5)).sum()),
        "a_acierto": int((common & hits & (abs(old - target) >= 0.5)).sum()),
        "a_error": int((common & ~hits & (abs(old - target) < 0.5)).sum()),
    }
    if key == "total":
        late = data["case"] == "pendiente"
        controls = ~arrivals & ~late
        row.update(
            controles=int(controls.sum()),
            fp=int((controls & emit).sum()),
            fp_nuevos=int((controls & emit & ~before).sum()),
            fp_evitados=int((controls & ~emit & before).sum()),
            pendientes=int(late.sum()),
            anticipaciones=int((late & emit).sum()),
            anticipaciones_nuevas=int((late & emit & ~before).sum()),
            anticipaciones_evitadas=int((late & ~emit & before).sum()),
        )
    return row


def write(work=WORK):
    work = Path(work)
    adoption = json.loads((work / "Adopcion659.json").read_bytes())
    winner = adoption["lector"]
    if winner != adoption["actual"]:
        raise ValueError("La adopción no coincide con el lector actual")
    groups = {}
    for cycle in (658, 659):
        arr = np.array(list(read(work, cycle, winner)), dtype=FIELDS)
        arr.sort(order=["camera", "id", "variant"])
        check(arr)
        groups[str(cycle)] = arr
    if np.intersect1d(*[a["id"] for a in groups.values()]).size:
        raise ValueError("Se repitieron familias entre las dos etapas")
    groups["conjunto"] = np.concatenate(list(groups.values()))
    per_family = {name: stability(a) for name, a in groups.items()}
    joint = groups["conjunto"]
    per_family["general"] = stability(joint[joint["source"] == "general"])
    lines = []
    for stage, rows in groups.items():
        for camera in CAMERAS:
            cell = rows[rows["camera"] == camera]
            for source in ("total", *SOURCES):
                sub = cell if source == "total" else cell[cell["source"] == source]
                for segment in SEGMENTS:
                    for model in dict.fromkeys((BASE, winner)):
                        row = stats(segment, sub, model, winner)
                        if row.get("fp_nuevos") or row.get("anticipaciones_nuevas"):
                            raise ValueError(
                                "El lector adoptado añade una alarma o anticipación"
                            )
                        lines.append(
                            {
                                "ensayo": stage,
                                "exposicion": camera,
                                "origen": source,
                                **row,
                            }
                        )
    with (work / "Balance659.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(lines[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)
    (work / "Estabilidad659.json").write_text(
        json.dumps(per_family, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    write()
