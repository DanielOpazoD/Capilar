"""Simulación óptica exploratoria de un cambio único de potencia a 1 s. Sin modificación del teléfono."""

import json

import numpy as np

from observacion570 import HERE


def compare(shift=False, n=4096):
    rng = np.random.default_rng(574810 + int(shift))
    # Siete instantes a cada lado. Omitir transición. El tiempo t está en segundos tras la retirada.
    grid = np.r_[np.arange(-8, -1), np.arange(2, 9)] / 30
    t = grid[None, :, None] + 1
    step = (t > 1).astype(float)

    def col(lo, hi):
        return rng.uniform(lo, hi, (n, 1, 1))

    amp = col(0.023, 0.072)
    d = col(1.3, 7.95)
    kinetics = col(0.68, 1.95)
    # El objeto se aclara bajo la fuente baja. En el gemelo lo aclara otra luz.
    effect = (
        amp
        * (10 ** (-((t / d) ** kinetics)))
        * np.concatenate([col(0.12, 0.35), np.ones_like(amp)], axis=2)
    )
    background = 1 + col(-0.035, 0.035) * (t - 1)
    gain = col(0.15, 0.36) * np.concatenate([col(0.8, 1.1), np.ones_like(amp)], 2)
    base = col(87, 148) * np.concatenate([col(1, 1.14), np.ones_like(amp)], 2)
    resting = (
        gain * base * (1 + rng.normal(0, 0.002 if not shift else 0.009, (n, 1, 2)))
    )
    drift = 1 + col(-0.02, 0.02) * (t - 1)
    if shift:
        drift = drift * (1 + rng.normal(0, 0.012, (n, 1, 2)))
        background = background + col(-0.16, 0.16) * (t - 1) ** 2
    noise = rng.normal(0, 0.055 if not shift else 0.135, (n, len(grid), 2))
    low = background * base * np.exp(effect)
    lift = step * gain * base * drift
    real = low + lift * np.exp(effect) + noise
    add = low + lift + noise
    # Una sombra o un cambio de geometría que afecta a las dos luces por igual sigue siendo indistinguible.
    common = real.copy()
    assert np.array_equal(real[:, :7], add[:, :7])
    design = np.column_stack(
        [np.ones(len(grid)), grid, (grid > 0).astype(float), np.maximum(grid, 0)]
    )
    projection = np.linalg.pinv(design)

    def estimate(signal):
        fit = np.einsum("ct,ntk->nck", projection, signal)
        color = fit[:, 0] / base[:, 0]
        change = fit[:, 2] / resting[:, 0]

        def rg(a):
            return np.log(a[:, 1] / a[:, 0])

        optical = rg(color)
        witness = rg(change)
        success = (
            (optical > 0.011)
            & (witness > 0.008)
            & (abs(witness - optical) < 0.42 * optical)
            & (signal.max((1, 2)) < 254)
        )
        return success

    return {
        "pares": n,
        "tejido_aceptado": int(estimate(real).sum()),
        "luz_aditiva_aceptada": int(estimate(add).sum()),
        "modulacion_comun_aceptada": int(estimate(common).sum()),
    }


if __name__ == "__main__":
    table = {"estable": compare(), "cambio": compare(True)}
    print(table)
    (HERE / "Diferencial574.json").write_text(json.dumps(table, indent=2) + "\n")
