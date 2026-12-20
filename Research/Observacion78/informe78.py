"""Reproducir el examen sellado incluso si hay metadatos de guante nulos.

El único sorted de detail mezclaba None y bool y abortaba al generar el
informe. Ordenar por la representación que ya se usa en las claves JSON.
"""
import runpy
import sys

if __name__ == "__main__":
    sys.argv[1:] = ["prueba"]
    runpy.run_module(
        "examen78",
        init_globals={"sorted": lambda values: sorted(values, key=str)},
        run_name="__main__",
    )
