"""Modificar la escala gris en las fuentes activas sin cambiar el RGB pasivo."""

import json

import numpy as np
from banco576 import TIME, family
from observacion576 import R, features

from reto588 import CODE, PRE, SUB, WORK, detect

START = 5895000
GROUPS = 120


def build(i):
    seed = START + i
    shifted = (i // 8) % 2 == 1
    rng = np.random.default_rng([seed, 588, 2])
    u = rng.uniform
    original = {k: v for k, *v in family(seed, shift=shifted)}
    d, level, rgb, tex, pose = original["llega"]
    x = features(rgb, tex, pose)
    h = -(original["extendida"][2] - rgb)[PRE, 13:, 0].mean() / 22
    assert 0.015 < h < 0.08 and level[80] >= 0.90
    assert original["detenida"][1].max() < 0.90 and original["pendiente"][1][80] < 0.90

    def profile(kind):
        return np.r_[np.zeros(PRE), 1 - original[kind][1]][:, None]

    # Un único movimiento de orientación acompaña las variantes de la familia.
    # El cambio de distancia efectiva se permite distinto entre ramas. No se
    # interpreta la dirección observada como diferencia de concentración.
    f = profile("llega")
    t = TIME[:, None]
    wave = np.sin(t * u(0.42, 2.45, (1, 2)) + u(0, 6.28, (1, 2)))
    spectral = u(0.93, 1.07, (1, 2))
    direct = u(-0.58, 0.58) * h * f ** u(0.71, 1.28)
    wobble = u(-0.002, 0.002, (1, 2)) * wave
    # La dirección espectral del tejido es variable. Con ello el cambio de
    # brillo no tiene un único coeficiente universal respecto del de color.
    tissue_gray = u(-0.03, 0.47) + u(-0.06, 0.06, (1, 2))
    both = f * h * spectral * (u(0.86, 1.14, (1, 2)) + u(0.025, 0.13) * wave)
    # Un filtro pasivo solo puede atenuar. Se simula por separado la ganancia
    # de iluminación local al acercarse el plano o cambiar la normal.
    opacity = u(0.72, 1.35) + u(-0.13, 0.13, (1, 2))
    gain = u(0.20, 1.87) * h * f ** u(0.74, 1.31) * (1 + u(-0.09, 0.09, (1, 2)) * wave)

    def rays(color, gray):
        return np.exp(gray[:, :, None] + color[:, :, None] * np.array([-0.5, 0.5]))

    filter_only = rays(both, -opacity * both)
    assert filter_only.max() <= 1
    ambient = np.concatenate([rgb[:, :13].mean(1, keepdims=True), rgb[:, 13:]], 1)
    red = ambient[:, :, 0] + ambient[:, :, 2]
    green = ambient[:, :, 2]
    neutral = u(0.25, 0.38, (1, 9, 2)) * np.exp(np.stack((red, green), 2) / 22)
    slots = SUB[None, :, None, None]
    low = neutral[:, None] * (
        1
        + slots * u(-0.007, 0.007, (1, 1, 9, 2)) * wave[:, None, None, :]
        + slots**2 * u(-0.00042, 0.00042, (1, 1, 9, 2))
    )
    reach = 1 + np.vstack([np.zeros(2), R]) @ u(-0.21, 0.21, (2, 2))
    sources = u(0.10, 0.16, (2, 1, 2)) * reach.T[:, :, None]
    lag = u(0.001, 0.085, (1, 2))
    pulses = CODE * (1 - lag) + np.roll(CODE, 1, axis=0) * lag
    drift = 1 + u(-0.014, 0.014, (1, 2)) * wave
    noise = rng.normal(size=low.shape) * u(0.00004, 0.00017)

    def observe(relative):
        inc = np.broadcast_to(sources, (len(t), *sources.shape)).copy()
        inc[:, :, 0] *= relative
        image = low + np.einsum("sc,tcpr->tspr", pulses, inc)
        raw = drift[:, None, None, :] * image + noise * np.sqrt(2 * image)
        center, spread, baseline, quality, brightness = detect(raw)
        z = np.empty((101, 12), dtype="f")
        z[:, 0] = -x[:, 55] / 22
        z[:, 1:3] = center
        z[:, 3] = x[:, 23] / 22
        z[:, 4:6] = spread
        z[:, 6] = x[0, 51] / 22
        z[:, 7:9] = baseline
        z[:, 9] = x[:, 39]
        z[:, 10:12] = quality
        return z, brightness

    def tissue(kind):
        color = profile(kind) * h * spectral
        return observe(rays(color, color * tissue_gray + direct + wobble))

    fixed = filter_only * np.exp(wobble[:, :, None])
    moving = fixed * np.exp((gain + direct)[:, :, None])
    # La intervención se aplica por igual a R y G antes del ruido.
    np.testing.assert_allclose(
        fixed[:, :, 1] / fixed[:, :, 0], moving[:, :, 1] / moving[:, :, 0], rtol=1e-12
    )
    one = fixed.copy()
    one[PRE:, rng.integers(2), :] = 1
    first = tissue("llega")
    cases = [
        ("llega", first),
        ("detenida", tissue("detenida")),
        ("sombra_fija", observe(fixed)),
        ("sombra_geometria", observe(moving)),
        ("sombra_una", observe(one)),
        ("pendiente", tissue("pendiente")),
    ]
    if seed % 5 == 0:
        cases.append(("copia", tuple(v.copy() for v in first)))
    for j, k in enumerate(rng.permutation(len(cases))):
        name, (z, b) = cases[k]
        assert np.array_equal(z[:, 6:9], first[0][:, 6:9])
        assert (np.array_equal(z, first[0]) and np.array_equal(b, first[1])) == (
            name in ("llega", "copia")
        )
        yield (
            x,
            z,
            b,
            {
                "id": f"{seed}.{j}",
                "grupo": seed,
                "caso": name,
                "verdad": d if name == "llega" else None,
                "reposo": bool((seed // 8) % 2),
                "variante": "adversa" if shifted else "habitual",
                "parIdentico": seed % 5 == 0 and name in ("llega", "copia"),
            },
        )


def main():
    arrays, channels, energy, rows = zip(
        *(row for i in range(GROUPS) for row in build(i))
    )
    longer = np.stack(arrays)
    light = np.stack(channels)
    brightness = np.stack(energy)
    assert len(rows) == 744 and sum(r["caso"] == "copia" for r in rows) == 24
    assert np.isfinite(brightness).all() and np.isfinite(light).all()
    np.testing.assert_array_equal(light[:, :, 0], -longer[:, :, 55] / 22)
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(
        WORK / "solape_x.npz",
        x=longer[:, :81],
        largo=longer,
        luz=light,
        brillo=brightness,
    )
    (WORK / "solape_y.json").write_text(json.dumps(rows, allow_nan=False))
    print("Familias", GROUPS, "filas", len(rows))
    # Prueba de diseño con el promedio de ambas fuentes de 0 a 0,4 s. No usa lectores.
    m = brightness[:, :5, :2].mean((1, 2))
    signs = {}
    for label in ("llega", "sombra_fija", "sombra_geometria"):
        ids = sorted((r["grupo"], j) for j, r in enumerate(rows) if r["caso"] == label)
        signs[label] = m[[j for _, j in ids]] > 0
        print(
            label,
            "brillo positivo",
            signs[label].sum(),
            "mismo signo que llegada",
            (signs[label] == signs["llega"]).sum(),
        )
    print("Calidad por modalidad", light[:, :, 9:].mean((0, 1)))


if __name__ == "__main__":
    main()
