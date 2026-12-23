"""Controles desconectados de la política, con todas las trayectorias comparables."""

import torch

from fisica368 import kinetic
from intermedio368 import input_cache
from perfiles366 import get
from red367 import decode, input_data


def controls(tag):
    torch.set_num_threads(1)
    rr, z = get(tag)
    inputs = input_cache(tag)["std"]
    shuffled = decode(inputs, "barajado")
    masked = decode(input_data(z, mask=True))
    physics = kinetic(z)
    aux = {}
    for i, r in enumerate(rr):
        aux[r["key"]] = {
            "physics": physics[i],
            "shuffled": shuffled["d"][i].astype(float).round(7).tolist(),
            "masked": masked["d"][i].astype(float).round(7).tolist(),
            "prior": inputs[1][i, 2].item(),
        }
    return aux
