"""Movimientos locales y duraciones distintas a 82, cruzados con la perfusión."""

import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import desafio82 as paired
import numpy as np

from peliculas83 import ROOT, SETS, base

SEEDS = range(3730001, 3730025)
HOME = ROOT / "desafio"
REPORT = Path(__file__).with_name("Desafio.json")
old_design = paired.design


def design(seed):
    camera, A, E, T, _ = old_design(seed)
    rng = np.random.default_rng([seed, 8373])
    # Alternar dos duraciones por celda de cámara, contraste y tiempo.
    slow = ((seed - SEEDS.start) % 6) >= 3
    width = float(rng.uniform(1.96, 2.85) if slow else rng.uniform(0.26, 0.49))
    onset = min(9.98 - width, T - 0.5 * width + float(rng.uniform(-0.35, 0.35)))
    return camera, A, E, T, (onset, width, float(rng.uniform(0.11, 0.31)))


def render(h, r, dest, camera, fields):
    if "artifact82" in r:
        onset, width, level = r["artifact82"]
        ix = h.layers[h.target][0]
        w = h.d.shape[1]
        y, x = np.divmod(ix, w)
        pos = base.sim.material(h, r)[0][0]
        u = ((x - pos[0]) * 90 / w).astype("f")
        v = ((y - pos[1]) * 90 / w).astype("f")
        # La misma trayectoria en ambos miembros del contraste y ambos tipos de luz.
        theta = np.random.default_rng([int(r["noise"]), 830]).uniform(-np.pi, np.pi)
        a = u * np.cos(theta) + v * np.sin(theta)
        b = v * np.cos(theta) - u * np.sin(theta)
        original = camera.compress

        def compress(rgb, t):
            original(rgb, t)
            phase = (t - onset) / width
            if not 0.0 < phase < 1.0:
                return
            power = np.float32(level * np.sin(np.pi * phase) ** 2)
            px = rgb.reshape(-1, 3)
            dx = a - 10 * (phase - 0.5)
            dy = b - 2.1 * np.sin(2 * np.pi * phase)
            if r["mode"] == "brillo":
                spot = np.exp(-(dx**2) / 4 - dy**2 / 16)
                px[ix] += power * spot[:, None] * np.array([1.0, 0.94, 0.88], dtype="f")
            else:
                spot = np.exp(-(dx**2) / 40 - dy**2 / 18)
                px[ix] *= 1.0 + power * spot[:, None] * np.array(
                    [0.18, -1.0, -0.54], dtype="f"
                )

        camera.compress = compress
    return base.gen.render(h, r, dest, camera, fields)


def setup():
    paired.SEEDS = SEEDS
    paired.ROOT = ROOT
    paired.HOME = HOME
    paired.REPORT = REPORT
    paired.design = design
    paired.render = render


def init():
    setup()
    paired.init()


def main(generate):
    if not __debug__:
        raise ValueError("No usar -O")
    setup()
    records = []
    for group in SETS:
        records.extend(paired.read(ROOT / f"{group}.json"))
    assert len(records) == 960
    file = ROOT / "desafio.json"
    if generate:
        assert not file.exists()
        (HOME / "clips").mkdir(exist_ok=False, parents=True)
        with ProcessPoolExecutor(7, initializer=init) as pool:
            for seed in pool.map(base.sim.work, [("desafio", s) for s in SEEDS]):
                print(seed, flush=True)
    rows = []
    for seed in SEEDS:
        block = paired.read(HOME / f"{seed}.json")
        if not generate:
            assert paired.verify(seed, [dict(r) for r in block]) == block
        rows.extend(block)
    assert len(rows) == 144
    for field in ("key", "sha"):
        assert len({r[field] for r in records + rows}) == 1104
    if generate:
        paired.publish(file, rows)
    assert paired.read(file) == rows
    report = dict(hands=24, videos=144, manifest=sha256(file.read_bytes()).hexdigest())
    for j in range(2, 6):
        q = np.array([r["deltaRGB82"] for r in rows[j::6]])
        report[str(j)] = dict(
            medianRGB=np.median(q, axis=0).tolist(),
            direction=int((q[:, 1] * (1 if j < 4 else -1) > 0).sum()),
        )
    for kind, suffix in [("perfusion", ""), ("light", "Light")]:
        field = "first" + suffix + "Difference82"
        clips = [r for r in rows if field in r]
        rec = dict(
            n=len(clips),
            early=sum(r[field] < r["protected" + suffix + "Frames82"] for r in clips),
            invisible=sum(r[field] >= round(30 * r["start"]) + 301 for r in clips),
        )
        assert rec["n"] == (72 if kind == "perfusion" else 96) and rec["early"] == 0
        report[kind] = rec
    if generate:
        REPORT.write_text(paired.json.dumps(report, indent=1) + "\n")
    assert paired.read(REPORT) == report
    print(report)


if __name__ == "__main__":
    main("--verificar" not in sys.argv)
