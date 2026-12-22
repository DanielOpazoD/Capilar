"""Nuevo banco de dos formatos. Sin reutilizar el examen principal."""

import sys
from pathlib import Path

import codec330 as scene
import codec330Matriz as matrix
import codec330Perfiles as profiles

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/ciclos330/replica/codec"
scene.FIRST = profiles.FIRST = 28000001
scene.SEEDS = range(scene.FIRST, scene.FIRST + 96)
scene.HOME = profiles.DEST = matrix.DEST = ROOT
scene.CLIPS = ROOT / "reto/clips"
matrix.STORE = ROOT / "preparacion"
matrix.OUTPUT = ROOT / "entradas"
profiles.CACHE = matrix.STORE / "banco"

if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    {
        "generar": lambda: scene.generate(6),
        "perfiles": profiles.prepare,
        "matriz": matrix.matrix,
    }[sys.argv[1]]()
