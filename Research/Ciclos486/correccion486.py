"""Prueba prospectiva dentro del simulador de la corrección elegida en 484."""

from fijo484 import fixed
from politica484 import reader
from revision484 import revised


def versions(row):
    row["484"] = reader(row)[0]
    row["484R"] = revised(row)[0]
    row["486"] = fixed(row)
    p, q = row["478R"], row["486"]
    if (p is None) != (q is None):
        raise ValueError("La prueba de tiempo no admite cambios de cobertura")
    if p:
        if p["side"] != q["side"] or p["at"] != q["at"]:
            raise ValueError("Cambio de lado o de instante de decisión")
        if p["side"] == 1 and p != q:
            raise ValueError("No se puede corregir una categoría")
        if p["side"] == -1 and not (
            0 < q["t"] < 8 and abs(q["t"] - p["t"]) <= 0.300001
        ):
            raise ValueError("Corrección temporal fuera de límites")
    return row
