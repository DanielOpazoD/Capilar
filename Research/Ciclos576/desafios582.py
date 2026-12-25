"""Desafíos de relieve y espectro local, sin usar modelos ni predicciones."""

import json

import numpy as np

from banco576 import family
from observacion576 import C, WORK, features


FIRST = 5830000
COUNT = 240
NC = len(C)
START = 20
U, V = C.T
QUADRATIC = np.column_stack([np.ones(NC), U, V, U**2, U * V, V**2])
HIGH = np.eye(NC) - QUADRATIC @ np.linalg.pinv(QUADRATIC)


def relief(rng, weights):
    """Iluminación local con manchas de diferente ancho y relieve residual por zona."""
    centers = rng.uniform(-0.56, 0.56, (4, 2))
    width = rng.uniform(0.13, 0.37, (4, 2))
    distance = ((C[:, None] - centers) / width) ** 2
    a = np.exp(-0.5 * distance.sum(2)) @ rng.normal(size=4)
    a += rng.normal(0, 0.088, NC)
    a -= np.average(a, weights=weights)
    a /= np.max(np.abs(a))
    assert np.linalg.norm(HIGH @ (weights * a)) > 1e-5
    return a


def build(i):
    seed = FIRST + i
    rng = np.random.default_rng([seed, 582])
    # Solo el generador utiliza los contrafactuales de 576 para recuperar el fondo.
    cases = {name: data for name, *data in family(seed)}
    target, level, z, texture, pose = cases["llega"]
    _, stop_level, stopped, _, _ = cases["detenida"]
    assert target > 0 and level[80] >= 0.90 and stop_level.max() < 0.90
    # El anillo de testigos tiene peso medio 1 en la extensión del instante inicial.
    vector = (cases["extendida"][2] - z)[START, NC:].mean(0)
    assert vector[2] > 0
    # La textura de la rama aditiva de 576 codifica la diferencia en log(G).
    field = (texture - cases["aditiva"][3])[:, :NC] / vector[2]
    weights = field[START]
    np.testing.assert_allclose(weights.mean(), 1, atol=1e-12)
    np.testing.assert_allclose(field[:START], 0, atol=1e-12)
    base = z.copy()
    base[:, :NC] -= field[:, :, None] * vector
    if seed % 7 == 0:
        # El generador base deja un control sin perturbaciones en estas familias.
        np.testing.assert_allclose(base, cases["sombra"][2], atol=1e-12)
    p = np.zeros((len(z), 1))
    p[START:, 0] = level

    def scene(spatial, spectrum):
        color = base.copy()
        color[:, :NC] += spatial[:, :, None] * spectrum
        return color

    # La sombra óptica sigue el promedio exacto de cada instante de la llegada.
    # En una de cada cinco familias copia además los 13 cambios locales exactamente.
    clone = (i // 16) % 5 == 0
    if clone:
        shadow = field
        shaded = z.copy()
    else:
        r1, r2 = relief(rng, weights), relief(rng, weights)
        footprint = 1 + rng.uniform(0.055, 0.38) * p * r1
        footprint += rng.uniform(0.04, 0.21) * 4 * p * (1 - p) * r2
        assert footprint.min() > 0
        shadow = field.mean(1, keepdims=True) * weights * footprint
        shaded = scene(shadow, vector)
    np.testing.assert_allclose(shaded.mean(1), z.mean(1), atol=1e-12)
    assert np.linalg.norm(shadow @ HIGH) > 1e-6

    # Mismo relieve, con espectro cambiante en B/G y G. Se preserva R/G por zona.
    phase = rng.uniform(0, 2 * np.pi) + p * rng.uniform(1.8, 5.6)
    chromatic = np.column_stack([np.zeros_like(p), np.cos(phase), np.sin(phase)])
    drift = rng.uniform(0.025, 0.17) * abs(vector[0]) * p * chromatic
    tinted = scene(shadow, (vector + drift)[:, None, :])
    np.testing.assert_allclose(tinted[:, :, 0], shaded[:, :, 0], atol=1e-12)
    assert np.max(np.abs(tinted - shaded)) > 1e-5

    # Control positivo sin relieve fino. Cada zona conserva la monotonía y el
    # déficit medio biológico vale exactamente 1 - p después de la retirada.
    initial = C @ rng.uniform(-0.09, 0.09, 2)
    phase_tilt = C @ rng.uniform(-0.055, 0.055, 2)
    flat = (1 - p) * (1 + initial + p * phase_tilt)
    flat[:START] = 0
    assert (np.diff(flat[START:], axis=0) <= 1e-12).all()
    np.testing.assert_allclose(flat[START:].mean(1), 1 - level, atol=1e-12)
    np.testing.assert_allclose(flat @ HIGH, 0, atol=1e-12)
    smooth = scene(flat, vector)

    # La recuperación se detiene. La iluminación compensa la diferencia con la
    # llegada en las 13 zonas y deja una señal de textura débil, si hay textura.
    additive = z[:, :NC] - stopped[:, :NC]
    np.testing.assert_allclose(stopped[:, :NC] + additive, z[:, :NC], atol=1e-12)
    texture_available = bool(np.any(texture))
    weak = texture.copy()
    if texture_available:
        weak[:, :NC] -= rng.uniform(0.04, 0.19) * additive[:, :, 2]

    rows = []
    for index, (kind, cause, color, q, identical) in enumerate(
        (
            ("llega", "original", z, texture, clone or not texture_available),
            ("sombra", "relieve", shaded, texture, clone),
            ("sombra", "deriva", tinted, texture, False),
            ("llega", "plana", smooth, texture, False),
            ("mixta", "aditiva", z, weak, not texture_available),
        )
    ):
        x = features(color, q, pose)
        if index:
            assert np.array_equal(x, rows[0][0]) == identical
            np.testing.assert_array_equal(color[:, NC:], z[:, NC:])
            np.testing.assert_array_equal(color[:START], z[:START])
        rows.append(
            (
                x,
                {
                    "id": f"{seed}.{index}",
                    "indice": index,
                    "grupo": seed,
                    "caso": kind,
                    "verdad": target if kind == "llega" else None,
                    "reposo": bool((seed // 8) % 2),
                    "causa": cause,
                    "variante": "identica" if identical else "distinta",
                },
            )
        )
    return rows


def main():
    raw, rows = zip(*(row for i in range(COUNT) for row in build(i)))
    full = np.stack(raw)
    assert full.shape == (COUNT * 5, 101, 60) and np.isfinite(full).all()
    assert len({row["id"] for row in rows}) == len(rows)
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(WORK / "relieve_x.npz", x=full[:, :81], largo=full)
    (WORK / "relieve_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(COUNT, "familias,", len(rows), "tomas")
    for cause in ("original", "relieve", "deriva", "plana", "aditiva"):
        copies = sum(r["causa"] == cause and r["variante"] == "identica" for r in rows)
        print(cause, copies, "tomas indistinguibles")


if __name__ == "__main__":
    main()
