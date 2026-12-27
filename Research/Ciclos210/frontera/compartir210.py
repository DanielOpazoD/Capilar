"""Reutilizar exclusivamente perfiles de videos iguales en la misma toma y codificación."""

import hashlib
import json
import os
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3] / "build/ciclos210"


def share():
    original = ROOT / "frontera"
    alternative = ROOT / "fina"
    base = json.loads((original / "Manifiesto.json").read_text())
    fine = json.loads((alternative / "Manifiesto.json").read_text())
    copied = 0
    for a, b in zip(base, fine, strict=True):
        if a["crf"] != b["crf"]:
            continue
        if a != b:
            raise ValueError("Manifiestos distintos para la misma codificación")
        mp4 = a["key"] + ".mp4"
        raw = (original / "reto/clips" / mp4).read_bytes()
        if (
            raw != (alternative / "reto/clips" / mp4).read_bytes()
            or hashlib.sha256(raw).hexdigest() != a["sha"]
        ):
            raise ValueError(mp4)
        profile = Path("registro") / (a["key"] + ".npz")
        origin = original / profile
        target = alternative / profile
        if not origin.exists() or target.exists():
            continue
        with np.load(origin) as z:
            if z["digest"].item() != a["sha"]:
                raise ValueError(profile)
        with tempfile.NamedTemporaryFile(
            dir=target.parent, delete=False, suffix=".tmp"
        ) as tmp:
            tmp.write(origin.read_bytes())
        try:
            # No sobrescribir una extracción que ya haya comenzado.
            os.link(tmp.name, target)
            copied += 1
        except FileExistsError:
            pass
        finally:
            Path(tmp.name).unlink()
    return copied


if __name__ == "__main__":
    print("perfiles compartidos", share())
