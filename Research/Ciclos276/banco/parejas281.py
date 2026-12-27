"""Comparaciones exhaustivas dentro de la mano, con el contrato del 251."""

from pathlib import Path
from unittest.mock import patch

import parejas251 as archived

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    with (
        patch.object(archived, "HERE", here),
        patch.object(archived, "W", here.parents[2] / "build/ciclos276/banco"),
    ):
        archived.main()
