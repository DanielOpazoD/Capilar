"""Medir y penalizar la sensibilidad a desplazamientos externos del color."""

import numpy as np
from campo277 import field
from optica278 import design, fit, load, summary, compare
from rutas276 import ROOT, T, write
from reticula270 import raw


def change(a, mode):
    rng = np.random.default_rng(278313)
    x = a.copy()
    u = np.linspace(0, 1, 38)[None, :, None]
    if mode == "training":
        # Derivas con dirección independiente de la trayectoria y de sus etiquetas.
        r = rng.uniform(-6, 6, (len(x), 1, 1))
        delta = r * u + rng.uniform(-3, 3, r.shape) * np.sin(2 * np.pi * u)
    elif mode == "ramp":
        delta = 6 * u
    elif mode == "step":
        delta = -4.5 * (u > 0.73)
    elif mode == "local":
        delta = 6 * u
    elif mode == "gain":
        delta = 0.04 * np.sin(3.86 * u)
    else:
        raise ValueError(mode)
    region = slice(127) if mode == "local" else slice(None)
    for j, sign in enumerate([1, -1]):
        z = x[:, 1:, region, j]
        z[:] = np.clip(z + sign * delta * (z if mode == "gain" else 1), 0, 255)
    return field(x)


def train():
    f, y, p = load("train")
    train = change(raw("train"), "training")
    val, truth, pairs = load("validation")
    vals = {
        "clean": val,
        **{k: change(raw("validation"), k) for k in ["ramp", "gain", "step", "local"]},
    }
    scores = {}
    for curved, tag in [(True, "curva"), (False, "plana")]:
        model = fit(design(f, curved), y, p, 3, design(train, curved))
        np.savez(ROOT / (tag + "Robusta278.npz"), **model)
        previous = dict(np.load(ROOT / (tag + "278.npz")))
        for version, h in [("antes", previous), ("despues", model)]:
            results = {}
            for k, data in vals.items():
                v = summary(data, h, curved)
                results[k] = compare(v[:, :, 0], truth, pairs)
            scores[tag + version] = results
            print(
                tag,
                version,
                [(k, round(w["tailMAE"], 4), w["control"]) for k, w in results.items()],
                flush=True,
            )
        for name in ["dev", "validation"]:
            out = summary(np.load(T / (name + "277.npy")), model, curved)
            np.save(T / (name + tag + "Robusta278.npy"), out)
    write(ROOT / "Deriva278.json", scores)


if __name__ == "__main__":
    train()
