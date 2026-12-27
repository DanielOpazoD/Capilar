"""Exportar los enteros NumPy sin tocar los criterios ni las operaciones del protocolo."""

import numpy as np
import torch
from capas66 import save

import pares75


def normalize(obj):
    if isinstance(obj, dict):
        return {k: normalize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [normalize(v) for v in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    return obj


if __name__ == "__main__":
    torch.set_num_threads(2)
    pares75.save = lambda target, obj: save(target, normalize(obj))
    pares75.compare()
