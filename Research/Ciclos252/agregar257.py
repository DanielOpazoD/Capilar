"""Adaptador de lectura para las filas históricas sin contraste registrado.

El análisis sellado solicita solo t2 (6 a <8 s) del archivo. El desglose por
contraste presupone un valor numérico en todas las filas de estrés, aunque
512 lecturas antiguas no lo tienen. NaN permite comparar sin atribuirles
contraste base o alto. Verificamos que no cambia la selección temporal.
"""

from unittest.mock import patch

from comparar257 import output
from metricas257 import strata


def compatible(rows):
    source = [
        dict(r, contrast=float("nan"))
        if r["bank"] == "estres" and r["contrast"] is None
        else r
        for r in rows
    ]
    groups = strata(source)
    assert [r["key"] for r in groups["t2"]] == [
        r["key"] for r in rows if r["T"] is not None and 6 <= r["T"] < 8
    ]
    return groups


if __name__ == "__main__":
    with patch("comparar257.strata", compatible):
        output()
