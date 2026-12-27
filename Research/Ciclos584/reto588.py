"""Desafío de transferencia con igual señal pasiva y códigos activos independientes.

La atribución de causas se utiliza exclusivamente al construir la radiancia.
El detector solo lee intensidades y los códigos nominales.
"""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco576 import TIME, family
from observacion576 import R, features

WORK = Path(__file__).resolve().parents[2] / "build/ciclos584"
START = 5889000
GROUPS = 240
PRE = 20
# Dos códigos binarios ortogonales tras retirar la media. Ambos son simétricos.
CODE = np.array([[0, 1, 1, 0, 0, 1, 1, 0], [0, 0, 1, 1, 1, 1, 0, 0]], float).T
READ = (2 * CODE - 1) / 4
SUB = np.linspace(-1, 1, len(CODE))
assert np.allclose(READ.T @ CODE, np.eye(2))
assert np.allclose(READ.T @ SUB, 0) and np.allclose(READ.sum(0), 0)


def detect(raw):
    """121 instantes, 8 estados, 1 centro + 8 testigos, 2 canales R y G."""
    safe = ((raw > 0) & (raw < 1)).all(axis=(1, 2, 3))
    y = np.rint(8191 * np.clip(raw, 0, 1)) / 8191
    gain = np.einsum("sc,tspr->tcpr", READ, y)
    quality = safe[:, None] & (gain > 0.012).all((2, 3))
    log = np.log(np.maximum(gain, 1e-6))
    ratio = log[:, :, :, 1] - log[:, :, :, 0]
    changes = ratio - np.median(ratio[:PRE], 0)
    ring = changes[:, :, 1:]
    center = changes[:, :, 0] - np.median(ring, 2)
    baseline = np.std(center[:PRE], 0, ddof=1)
    intensity = np.mean(log, axis=3)
    intensity -= np.median(intensity[:PRE], 0)
    common = np.median(intensity[:, :, 1:], 2)
    brightness = np.column_stack([intensity[:, :, 0] - common, common]).astype("f")
    return center[PRE:], ring.std(2)[PRE:], baseline, quality[PRE:], brightness[PRE:]


def frame(seed, shifted=False):
    rng = np.random.default_rng([seed, 588])
    u = rng.uniform
    cases = {k: v for k, *v in family(seed, shift=shifted)}
    target, level, rgb, texture, rotation = cases["llega"]
    x = features(rgb, texture, rotation)
    # El contraste de la componente programada se recupera de dos condiciones
    # del generador antiguo. Solo interviene en la construcción de las escenas.
    amount = -(cases["extendida"][2] - rgb)[PRE, 13:, 0].mean() / 22
    assert 0.015 < amount < 0.08
    assert level[80] >= 0.90 and cases["pendiente"][1][80] < 0.90
    assert cases["detenida"][1].max() < 0.90

    def deficit(profile):
        return np.r_[np.zeros(PRE), amount * (1 - profile)]

    tissue = deficit(level)
    field = np.concatenate([rgb[:, :13].mean(1, keepdims=True), rgb[:, 13:]], 1)
    passive = np.stack([field[:, :, 0] + field[:, :, 2], field[:, :, 2]], 2)
    ambient = u(0.26, 0.38, (1, 9, 2)) * np.exp(passive / 22)
    t = TIME[:, None]
    wave = np.sin(t * u(0.6, 4.5) + u(0, 6.28))
    # El término lineal desaparece con ambos códigos ideales. El cuadrático
    # no se cancela. El detector desconoce los errores reales de sincronización.
    slope = u(-0.004, 0.004, (1, 9, 2)) * wave[:, :, None]
    bend = u(-0.00035, 0.00035, (1, 9, 2)) * wave[:, :, None]
    grid = SUB[None, :, None, None]
    low = ambient[:, None] * (1 + grid * slope[:, None] + grid**2 * bend[:, None])
    drift = 1 + u(-0.012, 0.012, (1, 1, 2)) * wave[:, :, None]
    reach = 1 + np.vstack([np.zeros(2), R]) @ u(-0.18, 0.18, (2, 2))
    beams = u(0.10, 0.16, (2, 1, 2)) * reach.T[:, :, None]
    sensor = u(0.000035, 0.000155) * rng.normal(size=low.shape)
    lag = u(0.001, 0.09, (1, 2))
    pulses = CODE * (1 - lag) + np.roll(CODE, 1, axis=0) * lag
    bands = np.array([-0.28, 0.72])
    # Espectros de las dos fuentes casi coincidentes. El ruido y la óptica
    # de la cámara se mantienen dentro de cada familia.
    sensitivity = u(0.93, 1.07, (1, 2))
    chromatic = tissue[:, None] * sensitivity

    def render(center, ring=None, blend=0):
        inc = np.broadcast_to(beams, (len(t), *beams.shape)).copy()
        inc[:, :, 0] *= center
        if ring is not None:
            inc[:, :, 1:] *= ring
        mix = pulses * (1 - blend) + pulses[:, ::-1] * blend
        # Una pérdida de sincronía solo durante la observación conserva el
        # reposo de los demás miembros, incluido su estimador de ruido.
        active = np.einsum("sc,tcpr->tspr", pulses, inc)
        if blend:
            active[PRE:] = np.einsum("sc,tcpr->tspr", mix, inc[PRE:])
        image = low + active
        raw = drift[:, None] * image + sensor * np.sqrt(2 * image)
        center, spread, noise, quality, brightness = detect(raw)
        # Formato común. Ninguna etiqueta ni tiempo programado entra al lector.
        out = np.empty((101, 12), dtype=np.float32)
        out[:, 0] = -x[:, 55] / 22
        out[:, 1:3] = center
        out[:, 3] = x[:, 23] / 22
        out[:, 4:6] = spread
        out[:, 6] = x[0, 51] / 22
        out[:, 7:9] = noise
        out[:, 9] = x[:, 39]
        out[:, 10:12] = quality
        assert np.isfinite(out).all() and (out[:, 3:9] >= 0).all()
        return out, brightness

    def skin(remaining):
        return np.exp((remaining[:, None] * sensitivity)[:, :, None] * bands)

    # Una sombra cromática puede atenuar ambos canales y aun así volver el
    # cociente G/R indistinguible del cociente asociado al blanqueamiento.
    def shadow(depth):
        return np.exp(depth[:, :, None] * (bands - 1.5))

    one = int(rng.integers(2))
    local = np.eye(2)[one]
    drift_local = np.sin(t * u(0.35, 1.4, (1, 2)) + u(0, 6.28, (1, 2)))
    shared = u(0.78, 1.22, (1, 2)) + u(0.02, 0.19) * drift_local
    spread = 1 + u(-0.14, 0.14, (1, 2, 8))
    pollution = -chromatic[:, :, None] * spread * u(0.80, 1.15)
    mixed_ring = np.exp(pollution[:, :, :, None] * (bands + 1.1))
    highlight = chromatic * (u(0.76, 1.15, (1, 2)) + 0.09 * drift_local)
    veil = 1 + highlight[:, :, None] * np.array([0.30, 1.30])
    first = render(skin(tissue))
    both = shadow(chromatic * shared)
    assert both.max() <= 1
    items = [
        ("llega", first),
        ("detenida", render(skin(deficit(cases["detenida"][1])))),
        ("sombra_una", render(shadow(chromatic * local))),
        ("sombra_doble", render(both)),
        (
            "traslape",
            render(shadow(chromatic * local * u(1.6, 2.1)), blend=u(0.30, 0.49)),
        ),
        ("testigos", render(np.ones_like(both), ring=mixed_ring)),
        ("reflejo", render(veil)),
        ("pendiente", render(skin(deficit(cases["pendiente"][1])))),
    ]
    # El filtro multiplicativo común es, por construcción, un control imposible.
    # No se altera ni un bit, incluida la realización del ruido.
    if seed % 5 == 0:
        items.append(("copia", tuple(v.copy() for v in first)))
    assert all(np.array_equal(a[0][:, 0], first[0][:, 0]) for _, a in items)
    assert all(np.array_equal(a[0][:, 6:9], first[0][:, 6:9]) for _, a in items)
    for name, out in items[1:]:
        assert np.array_equal(out[0], first[0]) == (name == "copia")
        if name == "copia":
            np.testing.assert_array_equal(out[1], first[1])
    for j in rng.permutation(len(items)):
        kind, data = items[j]
        yield (
            x,
            data,
            {
                "id": f"{seed}.{j}",
                "grupo": seed,
                "caso": kind,
                "verdad": target if kind == "llega" else None,
                "reposo": bool((seed // 8) % 2),
                "variante": "adversa" if shifted else "habitual",
                "parIdentico": seed % 5 == 0 and kind in {"copia", "llega"},
            },
        )


def main():
    arrays, channels, rows = zip(
        *(
            row
            for i in range(GROUPS)
            for row in frame(START + i, shifted=bool((i // 16) % 2))
        )
    )
    longer = np.stack(arrays)
    light = np.stack([q[0] for q in channels])
    brightness = np.stack([q[1] for q in channels])
    assert brightness.shape == (1968, 101, 4) and np.isfinite(brightness).all()
    assert longer.shape == (1968, 101, 60) and light.shape == (1968, 101, 12)
    assert len({r["id"] for r in rows}) == len(rows)
    assert len({r["grupo"] for r in rows}) == GROUPS
    assert sum(r["caso"] == "copia" for r in rows) == 48
    assert sum(r["parIdentico"] for r in rows) == 96
    assert sum(r["caso"] == "pendiente" for r in rows) == GROUPS
    assert sum(r["verdad"] is not None for r in rows) == GROUPS
    np.testing.assert_array_equal(light[:, :, 0], -longer[:, :, 55] / 22)

    # El canal pasivo coincide en toda la familia. Al añadir los activos solo
    # pueden seguir siendo idénticos los pares marcados como copias exactas.
    def distinct(a):
        return len({sha256(row.tobytes()).digest() for row in a})

    assert distinct(longer) == GROUPS and distinct(light) == len(rows) - 48
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(
        WORK / "reto_x.npz",
        x=longer[:, :81],
        largo=longer,
        luz=light,
        brillo=brightness,
    )
    (WORK / "reto_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(len(rows), "series,", GROUPS, "familias")


if __name__ == "__main__":
    main()
