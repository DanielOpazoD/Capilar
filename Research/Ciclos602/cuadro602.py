"""Nuevas capturas simuladas a través del extractor de la app, en macOS."""

from pathlib import Path

import nativo600
import replica600

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos602"
if __name__ == "__main__":
    replica600.WORK = ROOT
    replica600.NAME = "swift"
    replica600.START = 61000
    replica600.COUNT = 64
    nativo600.BANKS["swift"] = (61000, 64)
    replica600.render()
    nativo600.generate("swift", ROOT)
