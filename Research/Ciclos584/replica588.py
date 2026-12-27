"""Réplicas con semillas nuevas para la hipótesis exploratoria 588B.

El aislamiento en una carpeta temporal permite invocar los dos generadores
originales con sus propias aserciones y sus nombres de salida habituales.
Ninguna referencia de los bancos iniciales ni predicción se usa en este paso.
"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import reto588
import solape588

WORK = Path(__file__).resolve().parents[2] / "build/ciclos584"
BLOCKS = (
    (reto588, "reto", 5900000, 240),
    (solape588, "solape", 5905000, 120),
)


def generate(generator, name, start, families, folder):
    assert generator.GROUPS == families
    prior = generator.START, generator.WORK
    try:
        generator.START, generator.WORK = start, folder
        generator.main()
    finally:
        generator.START, generator.WORK = prior
    rows = json.loads((folder / f"{name}_y.json").read_text())
    assert {row["grupo"] for row in rows} == set(range(start, start + families))
    assert len({row["id"] for row in rows}) == len(rows)
    with np.load(folder / f"{name}_x.npz", allow_pickle=False) as data:
        assert set(data.files) == {"x", "largo", "luz", "brillo"}
        assert data["luz"].shape == (len(rows), 101, 12)
        assert data["brillo"].shape == (len(rows), 101, 4)
        np.testing.assert_array_equal(data["x"], data["largo"][:, :81])
    print(name + "B", families, "familias", len(rows), "filas")


def main():
    WORK.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=WORK, prefix="replica588-") as tmp:
        folder = Path(tmp)
        for block in BLOCKS:
            generate(*block, folder)
        for _, name, _, _ in BLOCKS:
            for tag in ("x.npz", "y.json"):
                (folder / f"{name}_{tag}").replace(WORK / f"{name}B_{tag}")


if __name__ == "__main__":
    main()
