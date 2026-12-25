"""Réplica independiente de la comparación y sensibilidad a otras curvas."""

from banco596 import BLOCKS, generate

REPEAT = {"segunda": (6040000, 960), "alterna": (6042000, 240)}


def build():
    # Mantener los dos generadores. Solo se sustituyen las semillas.
    BLOCKS.update(REPEAT)
    for name in REPEAT:
        generate(name)


if __name__ == "__main__":
    build()
