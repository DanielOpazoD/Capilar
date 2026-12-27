"""Prueba pequeña de CPU. La evaluación final exige los tres atlas CUDA."""

import json

import numpy as np
import torch

from datos65 import ROOT
from generar65 import atlas, train

if __name__ == "__main__":
    torch.set_num_threads(4)
    data = json.loads((ROOT / "estadisticas.json").read_text())
    for i in range(3):
        net, log = train(data, i, "cpu", 96, 32)
        a = atlas(net, 12)
        print(i, [round(r["loss"], 4) for r in log], a["modes"].shape, a["det"].min())
        np.savez(ROOT / f"piloto{i}.npz", **a)
