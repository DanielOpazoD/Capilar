"""Dos pares de recuperación lenta por mano. Los objetivos ópticos permanecen fuera del lector."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco63 import pool_init
from banco67 import material, signals
from banco68 import Shade, design
from banco69 import paint
from capas66 import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r70"
OUT = HERE.parents[2] / "outputs/Capilar-70"
SETS = {
    key: range(2700001 + 1000 * i, 2700001 + 1000 * i + n)
    for i, (key, n) in enumerate(
        [
            ("piloto", 6),
            ("entrena", 288),
            ("verifica", 48),
            ("calibra", 144),
            ("examen", 160),
            ("replica", 160),
            ("borde", 96),
            ("escalera", 80),
        ]
    )
}
TRAIN = ("entrena", "verifica")
TEST = ("examen", "replica", "borde", "escalera")


def series(name, seed):
    if name == "escalera":
        # Fijar todo excepto hasta dónde progresa exactamente la misma recuperación.
        r, h, stage, amp = next(series("examen", seed))
        for end in (800, 875, 895, 899, 910, 950):
            key = sha256(f"E/{seed}/{end}".encode()).hexdigest()[:24]
            yield (
                dict(
                    r,
                    case=f"hasta{end}",
                    limit61=1 - end / 1000,
                    goal=r["virtual"] if end > 900 else None,
                    key=key,
                ),
                h,
                stage,
                amp,
            )
        return
    # Reproducir las mismas fuentes de variación que 69, con dos velocidades independientes.
    rng = np.random.default_rng([seed, 6900])
    pressure = [1.5, 3.0, 5.0, 10.0][(seed // 7 + seed) % 4]
    start = round((int(rng.integers(30, 61)) / 30.0 + 0.46 + pressure) * 30) / 30
    alternate = name == "replica" or name in (*TRAIN, "borde") and seed % 4 == 0
    scene = "desafio" if alternate and seed % 3 == 0 else "camara" if alternate else "entrena"
    rate = float(rng.uniform(0.84, 2.16))
    pulse = float(rng.uniform(0, 0.024))
    amp = float(rng.choice([0.62, 0.85, 1.0, 1.12]))
    atten = float(rng.uniform(0.74, 1.10))
    times = [float(rng.uniform(6.0, 7.5)), float(rng.uniform(7.5, 9.5))]
    law2 = str(rng.choice(["simple", "doble", "pausa"]))
    for j, (cfg, h, stage, (kind, law, z, _), _) in enumerate(design(scene, seed)):
        if j == 6:
            break
        limit = 0.105
        if j < 4:
            kind = "gemelo" if j % 2 else "lento"
            z = times[j // 2]
            if j >= 2:
                law = law2
            if name == "borde":
                kind = ["suave", "borde", "suave", "borde"][j]
                limit = 0.105 if j < 2 else 0.101
        if name == "borde" and j == 5:
            z = float(rng.uniform(10.01, 10.35))
        key = sha256(f"70/{seed}/{j}".encode()).hexdigest()[:24]
        r = dict(
            cfg,
            key=key,
            case=kind,
            law61=law,
            virtual=z,
            goal=z if kind == "lento" else None,
            limit61=limit,
            fps=30,
            start=start,
            pressure=pressure,
            amp=cfg["amp"] * amp,
            rate69=rate,
            pulse69=pulse,
            atten69=atten,
        )
        yield r, h, stage, amp


def fields(h, r, t):
    if r["case"].startswith("hasta"):
        y, ix, w, d, _ = signals(h, dict(r, case="lento", goal=r["virtual"]), t)
        frozen = r["limit61"]
        stop = np.flatnonzero(d < frozen)
        if len(stop):
            j = stop[0]
            y[j:] = y[j - 1] + (y[j] - y[j - 1]) * ((d[j - 1] - frozen) / (d[j - 1] - d[j]))
            d = y @ np.bincount(ix, weights=w, minlength=13)
        assert (d.min() < 0.1) == (r["goal"] is not None)
        return y, ix, w, d, r["goal"]
    if r["case"] not in ("suave", "borde"):
        return signals(h, r, t)
    y, ix, w, d, _ = signals(h, dict(r, case="lento", goal=r["virtual"]), t)
    frozen = r["limit61"]
    if r["case"] == "suave":
        y = frozen + (1.0 - frozen) * y
    else:
        j = np.flatnonzero(d < frozen)[0]
        y[j:] = y[j - 1] + (y[j] - y[j - 1]) * ((d[j - 1] - frozen) / (d[j - 1] - d[j]))
    d = y @ np.bincount(ix, weights=w, minlength=13)
    assert d.min() > 0.1
    return y, ix, w, d, None


def optical(h, r, target, weights, t):
    # Aislamos el componente debido al blanqueamiento. Sin cámara, pulso, brillo ni operador.
    y, _, _, d, _ = fields(h, r, t)
    base, coef = target
    u = y * r["amp"]
    value = base + sum(np.einsum("ijc,tj->tic", coef[j], u ** (j + 1)) for j in range(3))

    def encode(a):
        return 255 * np.clip(a * r["atten69"], 0.0, 1.0) ** (1 / 2.2)

    color = encode(value) - encode(base)
    return np.column_stack((y @ weights.T, d, color[:, :, 1], color.mean(1))).astype("f")


def work(pair):
    name, seed = pair
    home = ROOT / name
    rows = []
    for j, (r, h, stage, amp) in enumerate(series(name, seed)):
        if j == 0:
            pos, weights = material(h, r)
            xy = (pos + 0.5) * [48 / h.rest.shape[1], 80 / h.rest.shape[0]] - 0.5
            h.baseMaps = {}
        camera = Shade(r, h)
        camera.refine = True
        meta = paint(h, r, home / "clips", camera, fields)
        assert camera.n == 300
        rows.append(
            dict(
                seed=seed,
                key=r["key"],
                sha=meta["sha256"],
                case=r["case"],
                T=r["goal"],
                law=r["law61"],
                condition=stage,
                pressure=r["pressure"],
                start=r["start"],
                pre=r["start"] - r["pressure"] - 0.46,
                rate=r["rate69"],
                pulse=r["pulse69"],
                amplitude=amp,
                atten=r["atten69"],
                glove=bool(h.glove),
                fingers=h.n,
                fps=30,
                crf=r["crf"],
                auto=r["auto"],
                release=r["release"],
                xy=xy.tolist(),
                fork=meta["fork"],
            )
        )
    save(home / f"{seed}.json", rows)
    return seed


def main():
    for name in sys.argv[1:]:
        home = ROOT / name
        (home / "clips").mkdir(parents=True, exist_ok=True)
        todo = [(name, s) for s in SETS[name] if not (home / f"{s}.json").exists()]
        start = time.monotonic()
        with ProcessPoolExecutor(int(os.getenv("NCPU", "13")), initializer=pool_init) as pool:
            for j, _ in enumerate(pool.map(work, todo)):
                if (j + 1) % 24 == 0:
                    print(name, j + 1, round(time.monotonic() - start, 2), flush=True)
        meta = sum([json.loads((home / f"{i}.json").read_text()) for i in SETS[name]], [])
        assert len({r["sha"] for r in meta}) == len(meta) == 6 * len(SETS[name])
        save(ROOT / (name + ".json"), meta)
        print(name, len(meta), round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    main()
