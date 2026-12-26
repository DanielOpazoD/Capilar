"""Ilustraciones elegidas después de la evaluación para explicar mecanismos.

La selección usa únicamente el CSV de predicciones, sin recalcular tiempos.
El primer ejemplo busca el mayor adelanto de 618 entre las llegadas que
midió en ambas versiones. Las demás ilustraciones usan el caso central en
orden de semilla entre los que cumplen cada condición. Ninguna estima tasas.
"""

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from objetivo608 import family

from adversario618 import family as adapted
from visor618 import WORK


def _pairs(work):
    copies = {"luz618": {}, "tono618": {}}
    with (work / "Predicciones618.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["serie"] in copies:
                table = copies[row["serie"]]
                if row["id"] in table:
                    raise ValueError("Toma duplicada")
                table[row["id"]] = row
    original, other = copies.values()
    if not original or original.keys() != other.keys():
        raise ValueError("Pares incompletos")
    pairs = []
    for key, a in original.items():
        b = other[key]
        if any(a[x] != b[x] for x in ("grupo", "caso", "T90", "tardio")):
            raise ValueError(f"Referencia distinta para {key}")
        pairs.append((a, b))
    return pairs


def _matrix(z):
    if z.shape != (101, 13) or not np.isfinite(z).all():
        raise ValueError("Contraste inválido")
    return z.astype(float).round(6).tolist()


def _item(title, pair):
    original, other = pair
    seed = int(original["grupo"])
    index = int(original["id"].split(".")[-1])
    fam, clean = family("602", seed)
    changed = adapted(seed)
    a, b = fam[index], changed[index]
    y = float(original["T90"]) if original["T90"] else None
    if a[0] != b[0] or a[0] != original["caso"] or not math.isclose(a[1], y or 0):
        raise ValueError("La familia reconstruida difiere de la predicción")
    for field in (1, 2, 4, 5):
        np.testing.assert_array_equal(a[field], b[field])

    def record(row, scene):
        return {
            "z": _matrix(-scene[3][20:, :13, 0]),
            "base": float(row["612R"]) if row["612R"] else None,
            "actual": float(row["618"]) if row["618"] else None,
        }

    return {
        "nombre": title,
        "id": original["id"],
        "caso": original["caso"],
        "verdad": y,
        "normal": record(original, a),
        "adaptada": record(other, b),
        "ideal": _matrix(-clean[index, :, :, 0]),
    }


def samples(work=WORK):
    pairs = _pairs(Path(work))
    truth = np.array([float(a["T90"] or 0) for a, b in pairs])
    cases = np.array([a["caso"] for a, b in pairs])

    def predictions(key):
        return np.array([[float(x[key] or "nan") for x in pair] for pair in pairs])

    base = predictions("612R")
    actual = predictions("618")
    normal, local = np.isfinite(actual.T)
    hits = (abs(actual - truth[:, None]) < 0.5).all(axis=1)
    delta = actual[:, 1] - actual[:, 0]
    items = []
    used = set()

    def add(title, mask, earliest=False):
        ids = [i for i in np.flatnonzero(mask) if i not in used]
        if not ids:
            return
        i = min(ids, key=lambda j: delta[j]) if earliest else ids[len(ids) // 2]
        used.add(i)
        items.append(_item(f"{len(items) + 1:02d} · {title}", pairs[i]))

    add("Mayor adelanto con ajuste", (truth > 0) & normal & local & (delta < 0), True)
    add("Medición recuperada", (truth > 0) & hits & np.isnan(base).all(axis=1))
    add("Relleno lento", (truth >= 7.5) & hits)
    add("Pérdida de la medición", (truth > 0) & normal & ~local)
    add("Alarma con ajuste", (cases == "mixta") & ~normal & local)
    add(
        "Alarma evitada",
        (cases == "mixta") & (np.isfinite(base) & np.isnan(actual)).any(axis=1),
    )
    add("Anticipación con ajuste", (cases == "pendiente") & ~normal & local)
    add("Sombra aislada", (cases == "sombra") & ~normal & ~local)
    return items


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    dest = cli.parse_args().directorio
    data = samples(dest)
    (dest / "Ejemplos618.json").write_text(
        json.dumps(data, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    for r in data:
        print(
            r["nombre"],
            r["id"],
            r["verdad"],
            r["normal"]["actual"],
            r["adaptada"]["actual"],
        )
