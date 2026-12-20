"""Dos errores de localización ya conocidos. Prueba de regresión exclusivamente."""

import json
from pathlib import Path
import torch
import encuadre160 as framing
from anatomia163 import locate


def review():
    torch.set_num_threads(1)
    root = Path(__file__).resolve().parent

    def read(t, frames):
        import numpy as np

        return locate(t, np.stack(frames))

    framing.detail = read
    out = {}
    for key in ("P3", "P22"):
        _, out[key] = framing.test(root.parents[2] / "work/full" / (key + ".mp4"))
    (root / "r163/Publicos.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out)


if __name__ == "__main__":
    review()
