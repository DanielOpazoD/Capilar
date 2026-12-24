"""Predicciones por archivo. Ninguna identidad, pareja o etiqueta se suministra a las redes."""

import json
import numpy as np
from datos448 import WORK


def score(prefix):
    import inferir448, percepcion446

    rows = json.loads((WORK / (prefix + ".json")).read_text())
    x = np.load(WORK / (prefix + ".npy"))
    scores = inferir448.predict(x)
    visual = percepcion446.predict(x)
    for row, net, obs in zip(rows, scores, visual, strict=True):
        row.update(net=net, obs=obs)
    (WORK / (prefix + "_score.json")).write_text(json.dumps(rows, allow_nan=False))
    return rows


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for pref in sys.argv[1:]:
        print(pref, len(score(pref)), flush=True)
