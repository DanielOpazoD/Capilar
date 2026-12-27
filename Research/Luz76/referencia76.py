"""Caché separada de la lectura previa para no cambiar el estudio anterior."""

import sys

import torch

from bancos76 import HOME, NEW  # isort: skip
import referencia75 as ref

import temprana76 as early

if __name__ == "__main__":
    g = sys.argv[1]
    assert g in NEW
    ref.verify()
    ref.NEW = NEW
    ref.HOME = HOME
    ref.ROOT = early.light.ROOT
    ref.CACHE = HOME / "referencia"
    ref.CACHE.mkdir(exist_ok=True)
    torch.set_num_threads(2)
    ref.rebuild(g, ref.load(), {})
