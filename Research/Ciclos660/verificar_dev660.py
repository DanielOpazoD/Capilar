"""Compara desarrollo con la reconstrucción histórica, sin abrir reservas de 660."""

import fusion656
import huella647
import inferir654
import numpy as np
import perfil656
import torch
from decision657 import candidates

import banco660 as b

N = 17


def _first(arr):
    if isinstance(arr, np.ndarray):
        return arr[:N]
    return {key: values[:N] for key, values in arr.items()}


def check(name):
    if name[:4] not in b.DEV or name not in b.PLAN:
        raise ValueError("La auditoría solo admite series de desarrollo")
    cache = b.cached(name)
    prior = (*b.prior.cached(name), *fusion656.load_observations(name))
    for current, old in zip(cache, prior, strict=True):
        if isinstance(old, dict):
            if set(current) != set(old):
                raise ValueError("Cambió el conjunto de entradas de 657P")
            for key in old:
                np.testing.assert_array_equal(current[key], old[key])
        else:
            np.testing.assert_array_equal(current, old)

    # Muestra prefijada por posición, sin buscar casos adecuados a posteriori.
    args = next(b.blocks(name, N))
    np.testing.assert_allclose(perfil656.extract(*args), cache[-1][:N], atol=1e-9)
    np.testing.assert_allclose(huella647.spatial(args[0]), cache[5][:N], atol=1e-9)
    fresh = inferir654.predict(*args)[0]
    for key in ("ok", "t", "fixedEnd", "score"):
        np.testing.assert_allclose(fresh[key], cache[-2][key][:N], atol=1e-4)
    observed = candidates(*map(_first, cache))["657P"]
    with np.load(b.prior.WORK / f"{name}_cpu.npz", allow_pickle=False) as history:
        column = list(history["names"]).index("657P")
        previous = history["batch"][:N, column]
    np.testing.assert_allclose(observed, previous, atol=1e-6)
    return len(cache[-1])


if __name__ == "__main__":
    torch.set_num_threads(1)
    for split in b.DEV:
        for camera in b.CAMERAS:
            key = split + camera
            print(key, check(key), "observaciones comprobadas", flush=True)
