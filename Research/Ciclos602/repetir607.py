"""Prueba sellada del segundo ciclo, alejada de todas las familias previas."""

import sys

import nativo600
import replica600

from datos602 import BLOCKS, WORK, generate_all

TRIALS = {
    "nueva": (6110000, 1536),
    "otrasLuces": (6112000, 1024),
    "copias": (6114000, 384),
}
if __name__ == "__main__":
    if sys.argv[1] == "swift":
        replica600.WORK = WORK
        replica600.NAME = "swiftB"
        replica600.START = 62000
        replica600.COUNT = 128
        nativo600.BANKS["swiftB"] = (62000, 128)
        replica600.render()
        nativo600.generate("swiftB", WORK)
    else:
        BLOCKS.update(TRIALS)
        for name in TRIALS:
            generate_all(name)
