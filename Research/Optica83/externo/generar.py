"""Perfiles ópticos independientes. Solo Python y NumPy, sin datos o redes de Capilar."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parents[2] / "build" / "r83"
GROUPS = ("fija", "variable", "tardia", "nulo", "detenida", "detenidaVariable")
SHIFT = 1.25
COUNT = 96
CENTERS = 0.5 + 0.25 * np.arange(38)
SUB = np.maximum(0.46, CENTERS[:, None] + (np.arange(8) - 3.5) / 32)
TIMES = np.r_[np.full(8, -1.0), SUB.ravel()]
END = CENTERS + 0.125
SEED = 831159


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def srgb(linear):
    z = np.clip(linear, 0, 1)
    return np.where(z <= 0.0031308, 12.92 * z, 1.055 * z ** (1 / 2.4) - 0.055)


def deficit(t, goal, p, q):
    """Curva de soporte finito. Se fija d(goal)=0,10 en el verde difuso."""
    phase = np.arccos(2 * 0.1 ** (1 / q) - 1) * (np.maximum(t, 0.0) / goal) ** p
    return np.where(t < 0, 0.0, (0.5 + 0.5 * np.cos(np.minimum(np.pi, phase))) ** q)


def scene(i):
    rng = np.random.default_rng([SEED, i])
    lo, hi = ((1.4, 2.9), (3.0, 5.9), (6.0, 8.1))[i % 3]
    T = float(rng.uniform(lo, hi))
    p, q = rng.uniform(0.60, 1.35), rng.uniform(1.15, 3.5)
    stop = rng.uniform(0.115, 0.19)
    branch = T * (
        np.arccos(2 * stop ** (1 / q) - 1) / np.arccos(2 * 0.1 ** (1 / q) - 1)
    ) ** (1 / p)
    # Centro, interior, periferia, anillo de referencia y falange.
    angles = (np.arange(8) + rng.uniform()) * np.pi / 4
    xy = np.c_[np.cos(angles), np.sin(angles)]
    xy = np.vstack([[0.0, 0.0], 0.44 * xy[::2], 0.87 * xy, [0.03, -0.05], [0.11, 1.85]])
    tone = rng.uniform(0.105, 0.41)
    base = tone * np.array([rng.uniform(1.25, 1.68), 1.0, rng.uniform(0.55, 0.89)])
    reflectance = (
        base * rng.uniform(0.92, 1.08, (15, 1)) * rng.uniform(0.975, 1.025, (15, 3))
    )
    reflectance[-1] *= rng.uniform(0.8, 1.05)
    chroma = np.array([rng.uniform(0.13, 0.34), 1.0, rng.uniform(0.48, 0.89)])
    amp = rng.uniform(0.14, 0.61)
    local = amp * np.clip(
        1.1 - 0.37 * np.linalg.norm(xy[:13], axis=-1) + rng.normal(0, 0.08, 13),
        0.55,
        1.3,
    )
    weights = reflectance[:13, 1] * local
    hetero = rng.uniform(-0.34, 0.34, 13)
    hetero -= np.average(hetero, weights=weights)

    # Si el pulpejo recupera a ritmos distintos, su media ponderada sigue siendo exacta.
    def tissue(t, goal, halt=False):
        d = deficit(t, goal, p, q)
        if halt:
            d = np.where(t < 0, 0.0, np.maximum(d, stop))
        dz = d[:, None] * (1 + (1 - d[:, None]) * hetero)
        tau = np.log1p(local * dz)
        diffuse = np.broadcast_to(reflectance, (len(t), 15, 3)).copy()
        diffuse[:, :13] *= np.exp(tau[..., None] * chroma)
        recovered = (diffuse[:, :13, 1] - reflectance[None, :13, 1]).sum(
            1
        ) / weights.sum()
        np.testing.assert_allclose(recovered, d, atol=1e-12)
        return diffuse

    for goal in (T, T + SHIFT):
        np.testing.assert_allclose(
            deficit(np.array([goal]), goal, p, q), [0.10], atol=1e-12
        )
        tissue(np.array([goal]), goal)
    r = tissue(TIMES, T)
    s = tissue(TIMES, T, True)
    assert np.array_equal(r[TIMES <= branch], s[TIMES <= branch])
    # Dos fuentes direccionales. Las referencias reciben la misma trayectoria
    # temporal, con pesos espaciales distintos. El cambio no depende del T90.
    warm = np.array([1.26, 1.0, 0.61]) * rng.uniform(0.94, 1.06, 3)
    cold = np.array([0.74, 1.0, 1.28]) * rng.uniform(0.94, 1.06, 3)
    shade1 = np.clip(0.98 + 0.18 * xy[:, 0] - 0.08 * xy[:, 1], 0.60, 1.3)
    shade2 = np.clip(0.98 - 0.13 * xy[:, 0] + 0.10 * xy[:, 1], 0.60, 1.3)
    intensity = rng.uniform(0.77, 1.28)
    fraction = rng.uniform(0.38, 0.64)
    u = np.maximum(TIMES, 0.0)
    blend = fraction + 0.23 * np.sin(u * rng.uniform(0.53, 1.7))
    change = 1 + 0.13 * np.sin(u * rng.uniform(0.4, 1.5))
    reflection = rng.uniform(0.002, 0.017, (15, 1))
    wave = np.sin(TIMES * rng.uniform(5.0, 9.5) + rng.uniform(-3, 3))[:, None, None]
    pulse = 1 + rng.uniform(0.0002, 0.006) * wave * np.array([0.4, 1.0, 0.75])
    noise = rng.normal(size=(len(u), 15, 3))
    floor = rng.uniform(0.0007, 0.004)
    quality = rng.uniform(0.34, 0.91, (39, 15, 1))
    # Control sin recuperación. Brillo blanco localizado, disipación y segundo destello.
    bounce = rng.uniform(1.1, 7.2)
    flash = (
        rng.uniform(0.028, 0.16)
        * (
            np.exp(-u / rng.uniform(0.55, 2.35))
            + 0.61 * np.exp(-(((u - bounce) / 0.53) ** 2))
        )
        * (TIMES >= 0)
    )
    radial = np.exp(-np.sum((xy[:13] - rng.uniform(-0.3, 0.3, 2)) ** 2, 1) / 0.58)

    def sensor(medium, vary=False, glint=False):
        mix = blend if vary else np.full_like(u, fraction)
        ex = change if vary else np.ones_like(u)
        light = (
            intensity
            * ex[:, None, None]
            * (
                mix[:, None, None] * shade1[None, :, None] * warm
                + (1 - mix[:, None, None]) * shade2[None, :, None] * cold
            )
        )
        z = light * (medium * pulse + reflection[None])
        if glint:
            z[:, :13] += flash[:, None, None] * radial[None, :, None] * cold
        sampled = z + floor * noise * np.sqrt(0.20 + np.maximum(0, z))
        y = np.rint(255 * srgb(sampled)).reshape(39, 8, 15, 3).mean(1)
        return np.concatenate([y, quality], axis=-1).astype("f")

    clips = [
        sensor(r),
        sensor(r, True),
        sensor(tissue(TIMES, T + SHIFT)),
        sensor(reflectance[None], True, True),
        sensor(s),
        sensor(s, True),
    ]
    prefix = 1 + int(np.sum(END <= branch))
    for a, b in [(0, 4), (1, 5)]:
        assert np.array_equal(clips[a][:prefix], clips[b][:prefix])
        assert not np.array_equal(clips[a], clips[b])
    assert np.array_equal(clips[0][0], clips[1][0])
    assert np.array_equal(clips[0][:, 13:], clips[2][:, 13:])
    metadata = []
    for slot, mode in enumerate(GROUPS):
        truth = T if slot in (0, 1) else T + SHIFT if slot == 2 else None
        metadata.append(
            dict(
                scene=i,
                slot=slot,
                mode=mode,
                T=truth,
                original=T,
                band=i % 3,
                branch=float(branch),
                preBins=prefix - 1,
                stop=float(stop),
                tone=float(tone),
                contrast=float(amp),
                reboundTime=float(bounce) if slot == 3 else None,
            )
        )
    return np.stack(clips), metadata


def build():
    x, meta = zip(*(scene(i) for i in range(COUNT)))
    x = np.concatenate(x)
    assert x.shape == (COUNT * 6, 39, 15, 4) and np.isfinite(x).all()
    assert (
        x[..., :3].min() >= 0
        and x[..., :3].max() <= 255
        and np.all((x[..., 3] >= 0) & (x[..., 3] <= 1))
    )
    HOME.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(HOME / "externo.npz", x=x)
    (HOME / "externo.json").write_text(
        json.dumps([row for block in meta for row in block], indent=1, allow_nan=False)
        + "\n"
    )
    digest = {k: sha(HOME / k) for k in ("externo.npz", "externo.json")}
    (ROOT / "Huellas.json").write_text(json.dumps(digest, indent=1) + "\n")
    print(x.shape, HOME)


if __name__ == "__main__":
    build()
