"""Restituir clips temporales del refuerzo desde la semilla y verificar los bytes antes de instalarlos."""

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from banco558 import SEEDS, bank, group
from paneles558 import PLUS


def recover(selection):
    if group not in PLUS or not selection or not set(selection) <= set(SEEDS):
        raise ValueError("Se requiere un panel b0–b6 y semillas de ese panel")
    origin = bank.ROOT
    with tempfile.TemporaryDirectory(dir=origin) as scratch:
        bank.ROOT = Path(scratch)
        for folder in ["clips", "meta", "base", "fotos", "zonas"]:
            (bank.ROOT / folder).mkdir()
        try:
            bank.renderer()
            for seed in selection:
                old = json.loads((origin / f"meta/{seed}.json").read_text())
                assert len(old) == 9 and all(r["seed"] == seed for r in old)
                bank.make(seed)
                for r in old:
                    key = r["key"]
                    assert len(key) == 24 and all(c in "0123456789abcdef" for c in key)
                    p = bank.ROOT / "clips" / f"{key}.mp4"
                    dest = origin / "clips" / p.name
                    assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha"]
                    if not dest.exists():
                        shutil.move(p, dest)
                    else:
                        assert hashlib.sha256(dest.read_bytes()).hexdigest() == r["sha"]
                        p.unlink()
                print(seed, "9/9", flush=True)
        finally:
            bank.ROOT = origin


if __name__ == "__main__":
    recover([int(x) for x in sys.argv[1:]] or list(SEEDS))
