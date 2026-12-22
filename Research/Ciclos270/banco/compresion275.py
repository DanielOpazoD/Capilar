"""Aplicar sin cambios la repetición de 269 a las nuevas manos, en un solo proceso."""

from pathlib import Path
from unittest.mock import patch

import compresion269 as protocol

from generar import W, d, g, s

EXTRA = W.parent / "confirmacion/banco"


def cohorts():
    return [(W / "173", arm, seeds, 2) for arm, seeds in s.SETS["173"].items()] + [
        (W / "deriva", "reto", d.SEEDS, 2),
        (W / "estres", "reto", g.SEEDS, 4),
        (EXTRA / "estres", "reto", range(20400001, 20400049), 4),
    ]


if __name__ == "__main__":
    assert (
        __debug__ and W == Path(__file__).resolve().parents[3] / "build/ciclos270/banco"
    )
    assert protocol.W == W and protocol.EXTRA == EXTRA
    with patch.object(protocol, "cohorts", cohorts):
        protocol.main()
