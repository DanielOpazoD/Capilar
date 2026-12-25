"""Estrés angular por familias. Independiente de los modelos y de los bancos previos."""

import json

import numpy as np

from observacion576 import WORK, C, R, features

ORIGIN = 5802000
CASES = (
    "llega",
    "detenida",
    "sombra",
    "aditiva",
    "extendida",
    "giro",
    "mixta",
    "pendiente",
)
DURATIONS = (1.0, 3.0, 5.0, 6.0, 6.5, 7.0, 7.5, 7.8, 7.99)
SENSORS = ("completa", "un_eje", "poco_giro_previo", "sin_textura", "sin_pose")
MOVES = ("sincrona", "independiente", "rebote")
VARIANTS = ("misma_respuesta", "amplitud_equiparada")
COUNT = (len(DURATIONS) - 1) * len(SENSORS) * len(MOVES) * len(VARIANTS)
TIME = np.r_[np.arange(-40, -20), np.arange(101)] * 0.1
POST = (TIME >= 0).astype(float)
P = np.vstack([C, R])
NC = len(C)


def family(i):
    seed = ORIGIN + i
    rng = np.random.default_rng(seed)
    uniform = rng.uniform
    j, band = divmod(i, len(DURATIONS) - 1)
    j, variant = divmod(j, len(VARIANTS))
    sensor, move = divmod(j, len(MOVES))
    sensor, move, variant = SENSORS[sensor], MOVES[move], VARIANTS[variant]
    d = uniform(*DURATIONS[band : band + 2])
    late = uniform(8.01, 9.99)
    # Dos decaimientos. Se impone el cruce del promedio de las 13 zonas en d.
    mix, b = uniform(0.12, 0.34), uniform(0.72, 1.26)
    a = -np.log10((0.1 - mix * 10**-b) / (1 - mix))
    ka, kb = uniform(0.72, 1.93), uniform(0.68, 1.68)

    def remaining(t, duration):
        x = np.maximum(t, 0) / duration
        return (1 - mix) * 10 ** (-a * x**ka) + mix * 10 ** (-b * x**kb)

    assert abs(remaining(d, d) - 0.1) < 1e-12
    f = remaining(TIME, d)
    f_late = remaining(TIME, late)
    assert f[100] < 0.10 < f_late[100] and f_late[-1] < 0.10
    w = 1 + P @ uniform(-0.32, 0.32, 2)
    hue = uniform(0.46, 1.24) * np.array([-1, uniform(-0.71, 0.28), uniform(1, 1.54)])

    def centered(limit):
        field = C @ uniform(-1, 1, 2) + rng.normal(0, 0.10, NC)
        field -= np.average(field, weights=w[:NC])
        return field * limit / max(0.01, np.abs(field).max())

    lag, bend = centered(uniform(0.02, 0.34)), centered(uniform(0.02, 0.20))

    def tissue(deficit):
        p = 1 - deficit[:, None]
        field = (deficit * POST)[:, None] * w[:NC] * (1 + p * (lag + bend * p))
        np.testing.assert_allclose(field.mean(1), deficit * POST, atol=1e-12)
        assert np.all(np.diff(field[20:], axis=0) <= 1e-10)
        return field[:, :, None] * hue

    def incomplete(ceiling):
        # Desaceleración suave hacia un techo inferior al 90 %.
        k = uniform(36, 60)
        p = 1 - f
        return tissue(1 - p / (1 + (p / ceiling) ** k) ** (1 / k))

    bio = tissue(f)
    stopped = incomplete(uniform(0.874, 0.8998))
    partial = incomplete(uniform(0.75, 0.878))
    pending = tissue(f_late)

    # Una trayectoria física compartida por los ocho casos, incluso antes de soltar.
    phase = TIME[:, None] * uniform(1.8, 4.6, 2) + uniform(0, 2 * np.pi, 2)
    jitter = np.sin(phase) * uniform(0.06, 0.16, 2)
    jitter += 0.015 * np.cos(phase * 2.17)
    if sensor == "un_eje":
        jitter[:20, 0] *= 0.025
    elif sensor == "poco_giro_previo":
        jitter[:20] *= 0.035
    elapsed = np.maximum(TIME, 0)
    if move == "sincrona":
        pulse = f
    elif move == "independiente":
        pulse = 10 ** (-((elapsed / uniform(1.7, 8.7)) ** uniform(0.7, 2.0)))
    else:
        pulse = np.exp(-elapsed / uniform(0.65, 2.5)) * np.cos(
            elapsed * uniform(1.1, 2.3)
        )
    swing = uniform(0.44, 1.16)
    angles = jitter.copy()
    angles[:, 0] += swing * POST * pulse
    angles[:, 1] += swing * POST * uniform(-0.28, 0.28) * (pulse - pulse**2)
    theta = uniform(-np.pi, np.pi)
    rotation = np.array(
        [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]]
    )
    observed = angles @ rotation + rng.normal(0, 0.0035, angles.shape)
    if sensor == "sin_pose":
        observed[:] = np.nan

    # Respuesta cromática local a ambos ángulos. Cerca de un giro axial unitario
    # su ganancia es uno, con curvatura, acoplamiento y pendiente espacial variables.
    u, v = (angles / swing).T
    curvature = uniform(-0.14, 0.22) + C @ uniform(-0.06, 0.06, 2)
    side = uniform(-0.35, 0.35) + C @ uniform(-0.15, 0.15, 2)
    coupling = uniform(-0.17, 0.17)
    gain = uniform(0.34, 1.10) if variant == "misma_respuesta" else uniform(0.06, 0.60)
    gain_only = gain if variant == "misma_respuesta" else gain + 1

    def angular(g):
        field = u[:, None] + (u**2 - u)[:, None] * curvature + v[:, None] * side
        field += coupling * (u * v)[:, None]
        return (g * field * w[:NC])[:, :, None] * hue

    # Iluminación ambiental, ruido y textura observables en centro y periferia.
    phi = TIME[:, None] * uniform(0.7, 3.1) + uniform(-3, 3)
    light = np.cos(phi + P @ uniform(-0.55, 0.55, 2))
    ambient = light[:, :, None] * np.array([0.067, -0.031, 0.22])
    ambient += ((u + v)[:, None] * (1 + P @ uniform(-0.25, 0.25, 2)))[:, :, None] * (
        np.array([-0.04, 0.03, 0.12])
    )
    ambient += rng.normal(0, uniform(0.004, 0.024), ambient.shape)
    texture = 0.022 * light + rng.normal(0, uniform(0.018, 0.14), light.shape)
    texture += (0.012 * u + 0.023 * v)[:, None]
    texture_loss = uniform(0.53, 1.28) * (1 + C @ uniform(-0.17, 0.17, 2))
    shade = 1 + np.sin(1.13 * phi) * (C @ uniform(-0.61, 0.61, 2))
    shadow = ((POST * f)[:, None] * w[:NC] * shade)[:, :, None] * hue
    spill = ((POST * f)[:, None] * w[NC:])[:, :, None] * hue
    rows = []
    for index, case in enumerate(CASES):
        z, q = ambient.copy(), texture.copy()
        z[:, :NC] += angular(gain_only if case == "giro" else gain)
        if case in ("llega", "aditiva", "mixta", "extendida"):
            z[:, :NC] += bio
            if case == "aditiva":
                q[:, :NC] -= texture_loss * bio[:, :, 2]
            if case == "mixta":
                q[:, :NC] -= texture_loss * (bio - partial)[:, :, 2]
            if case == "extendida":
                z[:, NC:] += spill
        elif case == "sombra":
            z[:, :NC] += shadow
        elif case == "detenida":
            z[:, :NC] += stopped
        elif case == "pendiente":
            z[:, :NC] += pending
        else:
            assert case == "giro"
        if sensor == "sin_textura":
            q.fill(0)
        x = features(z, q, observed)
        rows.append(
            (
                x,
                {
                    "id": f"{seed}.{index}",
                    "grupo": seed,
                    "caso": case,
                    "verdad": d if case == "llega" else None,
                    "reposo": False,
                    "variante": variant,
                    "trayectoria": move,
                    "sensor": sensor,
                },
            )
        )
    for x, _ in rows:
        np.testing.assert_array_equal(rows[0][0][:, 46:50], x[:, 46:50])
        assert (x[:, 48] == (sensor != "sin_pose")).all()
        if sensor == "sin_textura":
            assert (x[:, 40:45] == 0).all() and (x[:, 45] == 1).all()
    if sensor == "sin_textura":
        for index in (3, 6):
            np.testing.assert_array_equal(rows[0][0], rows[index][0])
    return rows


def main():
    arrays, rows = zip(*(row for i in range(COUNT) for row in family(i)))
    full = np.stack(arrays)
    assert full.shape == (8 * COUNT, 101, 60) and np.isfinite(full).all()
    assert len({row["id"] for row in rows}) == len(rows)
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(WORK / "movimiento_x.npz", x=full[:, :81], largo=full)
    (WORK / "movimiento_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(COUNT, "familias,", len(rows), "series", flush=True)


if __name__ == "__main__":
    main()
