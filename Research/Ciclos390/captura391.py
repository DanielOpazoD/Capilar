"""Regenerar los parches del banco histórico 384 con el instrumento de 385."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import banco384
import captura385

CACHE = Path(__file__).resolve().parents[2] / "build/ciclos390/codec391"
TEST = tuple(banco384.GROUPS["estres"])


def init():
    captura385.ROOT = banco384.ROOT
    captura385.GROUPS = banco384.GROUPS
    captura385.CACHE = CACHE
    captura385.renderer = banco384.renderer
    captura385.init()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Habilitar aserciones de integridad")
    CACHE.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for i, seed in enumerate(pool.map(captura385.capture, TEST), 1):
            print(i, seed, flush=True)
