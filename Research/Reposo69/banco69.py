"""Vídeos de prueba con duración del contacto independiente de la ley de recuperación."""

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from banco63 import pool_init
from banco67 import material, signals
from banco68 import Shade, design
from capas66 import save
from motor65 import contact
from onda54 import F, motion, remaining

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r69"
OUT = HERE.parents[2] / "outputs/Capilar-69"
SETS = {
    k: range(2600001 + i * 1000, 2600001 + i * 1000 + n)
    for i, (k, n) in enumerate(
        [
            ("piloto", 8),
            ("entrena", 448),
            ("verifica", 64),
            ("ajuste", 192),
            ("limites", 112),
            ("examen", 192),
            ("replica", 160),
            ("estres", 48),
        ]
    )
}


def work(job):
    name, seed = job
    folder = ROOT / name
    rng = np.random.default_rng([seed, 6900])
    # Romper asociación entre la óptica determinada por la semilla y el tiempo de compresión.
    pressure = [1.5, 3.0, 5.0, 10.0][(seed // 7 + seed) % 4]
    rest = int(rng.integers(30, 61)) / 30.0
    start = round((rest + 0.46 + pressure) * 30) / 30.0
    scene = (
        "desafio"
        if name == "replica" and seed % 3 == 0
        else "camara"
        if name == "replica"
        else "entrena"
    )
    rate = float(rng.uniform(0.84, 2.16))
    pulse = float(rng.uniform(0, 0.024))
    amp = float(rng.choice([0.62, 0.85, 1.0, 1.12]))
    atten = float(rng.uniform(0.74, 1.10))
    rows = []
    for j, (cfg, h, stage, (kind, law, z, _), _) in enumerate(design(scene, seed)):
        if j == 6:
            break
        key = sha256(f"69/{seed}/{j}".encode()).hexdigest()[:24]
        goal = z if kind in ("lento", "corto") else None
        r = dict(
            cfg,
            fps=30,
            start=start,
            pressure=pressure,
            key=key,
            case=kind,
            law61=law,
            virtual=z,
            goal=goal,
            limit61=0.105,
            amp=cfg["amp"] * amp,
            rate69=rate,
            pulse69=pulse,
            atten69=atten,
        )
        if j == 0:
            # Solo para comprobar la localización y simular un toque, jamás entra al lector automático.
            pos = material(h, r)[0]
            xy = (pos + 0.5) * [48 / h.rest.shape[1], 80 / h.rest.shape[0]] - 0.5
        cam = Shade(r, h)
        cam.refine = True
        if not hasattr(h, "baseMaps"):
            h.baseMaps = {}
        meta = paint(h, r, folder / "clips", cam, signals)
        assert cam.n == 300
        rows.append(
            dict(
                seed=seed,
                key=key,
                case=kind,
                T=goal,
                law=law,
                condition=stage,
                start=start,
                pre=start - pressure - 0.46,
                pressure=pressure,
                rate=rate,
                pulse=pulse,
                amplitude=amp,
                atten=atten,
                glove=bool(h.glove),
                fingers=h.n,
                release=r["release"],
                sha=meta["sha256"],
                fps=30,
                crf=r["crf"],
                auto=r["auto"],
                xy=xy.tolist(),
                fork=meta["fork"],
            )
        )
    save(folder / f"{seed}.json", rows)
    return seed


def main():
    for name in sys.argv[1:]:
        folder = ROOT / name
        (folder / "clips").mkdir(parents=True, exist_ok=True)
        todo = [(name, i) for i in SETS[name] if not (folder / f"{i}.json").exists()]
        tic = time.monotonic()
        with ProcessPoolExecutor(int(os.getenv("NCPU", "13")), initializer=pool_init) as pool:
            for i, _ in enumerate(pool.map(work, todo)):
                if (i + 1) % 16 == 0:
                    print(name, i + 1, round(time.monotonic() - tic, 1), flush=True)
        rows = sum([json.loads((folder / f"{s}.json").read_text()) for s in SETS[name]], [])
        assert len(set(r["sha"] for r in rows)) == len(rows) == 6 * len(SETS[name])
        save(ROOT / f"{name}.json", rows)
        print(name, len(rows), round(time.monotonic() - tic, 1), flush=True)


# Ruta de color y cámara adaptada de Eleccion54/onda54.py. Mantener el punto de intervención explícito.
def paint(self, r, dest, cv, fields):
    h, w = self.d.shape[:2]
    fps = r["fps"]
    rng = np.random.default_rng(r["noise"])
    t = np.arange(-round(r["start"] * fps), 10 * fps + 1) / fps
    u = np.maximum(t, 0.0)
    pulse = np.clip((t + r["pressure"]) / 0.35, 0, 1)
    curves, group, weight, deficit, goal = fields(self, r, t)
    r = dict(r, T=goal)
    other = (remaining(t, r["other"], 1.24) * pulse * 0.94).astype(F)
    occ = np.clip(np.maximum((-r["pressure"] - 0.07 - t) / 0.39, t / r["release"]), 0, 1)
    shift = (motion(t, r) * w / 90).astype(F)
    wb = (r["wb"] * np.exp(-u / 1.38) * (t >= 0))[:, None] * np.array([0.5, 1.0, 1.24])
    gain = (
        (1.0 + wb + r["flicker"] * np.sin(2 * np.pi * 1.45 * t + r["phase"])[:, None]) * self.gain
    ).astype(F)
    loc, xx, yy, brightness, trail = self.light(r, t, w)
    gain *= 1.0 + (r["pulse"] * (t >= 0) * np.sin(0.76 * u + r["phase2"]))[:, None]
    tint = np.asarray(r["tint"], dtype=F)
    scale = F(-0.50 / r["radius"] ** 2)
    grid = np.linspace(0.0, 1.0, 65536)
    knee = r["knee"] if r["auto"] else 0.0
    grid = grid * (1.0 + knee) / (1.0 + knee * grid)
    grid = (grid + r["black"]) / (1.0 + r["black"])
    exposure = np.ones(3, dtype=F)
    reference = None
    rate = 1.0 - np.exp(-1.0 / (fps * r["lag"]))
    path = dest / (r["key"] + ".mp4")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-crf",
        str(r["crf"]),
        "-pix_fmt",
        "yuv420p",
        "-tune",
        "zerolatency",
        "-x264-params",
        "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0",
        str(path),
    ]
    lut = np.rint(255 * grid ** (1.0 / self.gamma)).astype("uint8")
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for k, sec in enumerate(t):
            rgb = self.rest.copy()
            flat = rgb.reshape(-1, 3)
            d = deficit[k]
            # Cambia la distribución entre zonas. La media es la misma en los dos miembros del par.
            patch_deficit = curves[k, group].astype(F) if r["wave"] else np.full(len(group), d, dtype=F)
            if sec >= 0:
                assert abs(weight @ patch_deficit - d) < 1.0e-5
            ix, (a, b, c), _ = self.layers[self.target]
            local = patch_deficit[:, None] * F(pulse[k] * r["amp"])
            flat[ix] += local * (a + local * (b + local * c))
            if r["neighbor"]:
                ix, (a, b, c), shine = self.layers[self.other]
                v = other[k]
                flat[ix] += v * (a + v * (b + v * c)) + shine * F(
                    0.1 * (sec >= 0) * np.exp(-u[k] / 2.25)
                )
            # Deformación según el tiempo transcurrido desde el contacto.
            elapsed = sec + r["pressure"] - 1.6
            cv.compress(rgb, sec if sec >= 0 else min(elapsed, -0.001))
            blood = r["pulse69"] * np.sin(2 * np.pi * r["rate69"] * sec + r["phase2"])
            depth = (1 - pulse[k] * patch_deficit)[:, None]
            flat[self.layers[self.target][0]] *= r["atten69"] * (
                1 - depth * blood * np.array([0.32, 1.0, 0.76], dtype=F)
            )
            if brightness[k] > 0:
                px, py = trail[k]
                flat[loc] += (
                    brightness[k] * np.exp(scale * ((xx - px) ** 2 + (yy - py) ** 2))[:, None] * tint
                )
            if occ[k] < 1.0:
                ix, color, shade = self.operator(occ[k])
                rgb *= shade[:, :, None]
                flat[ix] = color
                if r.get("contact65", 0):
                    rgb *= contact(self, ix, occ[k], r["contact65"])[..., None]
            rgb = cv.GaussianBlur(rgb, (0, 0), self.sigma)
            if sec > 0.0:
                x, y = shift[k]
                rgb = cv.warpAffine(
                    rgb, np.array([[1, 0, x], [0, 1, y]], "f"), (w, h), borderMode=cv.BORDER_REPLICATE
                )
            rgb *= gain[k]
            if r["auto"]:
                # Solo realimenta medias de fotogramas recibidos. No utiliza T,
                # la máscara verdadera ni el instante de retirada.
                metered = rgb[::6, ::6].mean((0, 1)).clip(0.01)
                if reference is None:
                    reference = metered
                target = np.log(reference / metered)
                log_gain = r["adapt"] * (0.62 * target.mean() + 0.38 * target)
                rgb *= exposure
                exposure += rate * (np.exp(log_gain).clip(0.6, 1.5) - exposure)
            rgb += rng.standard_normal(rgb.shape, dtype=F) * F(self.noise)
            encoded = lut[np.rint(rgb.clip(0.0, 1.0) * 65535).astype("uint16")]
            if k == 0:
                cv.still = encoded[:, :, ::-1].copy()
            proc.stdin.write(encoded.tobytes())
    if proc.returncode:
        raise RuntimeError(path)
    return dict(
        r,
        glove=self.glove,
        n=self.n,
        side=self.side,
        target=self.target,
        center=self.xy.tolist(),
        fork=int(np.flatnonzero(deficit <= 0.105000001)[0])
        if r["case"] in ("gemelo", "detenido")
        else None,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    main()
