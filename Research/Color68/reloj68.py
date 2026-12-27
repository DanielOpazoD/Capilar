"""Auditoría de cronómetros espurios. Reloj exógeno desde el primer fotograma de cámara."""

import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco63 import pool_init
from banco67 import series, signals
from capas66 import decode, samples, scene
from motor65 import Mechanics, render
from relevo67 import read

from banco68 import HERE, ROOT, SETS, Shade, design, save, sha

IDS = range(2510001, 2510049)


class FreeLight(Mechanics):
    """Reproyectar el material antes de interponer el dedo. No proyectar al operador sobre sí mismo."""

    def __init__(self, r, h):
        super().__init__(r, h)
        t = np.arange(18 * r["fps"] + 2) / r["fps"]
        phase = r["phi62"]
        amp = r["tilt"] * np.pi / 180.0
        self.traj = np.stack(
            (
                amp * np.sin(0.81 * t + phase),
                0.6 * amp * np.cos(0.7 * t - 0.4 * phase),
                np.zeros_like(t),
            ),
            1,
        )
        self.k = 0
        self.meter = 0
        self.spot = np.exp(-np.sum((self.rel[:, :2] / [3.5, 4.5]) ** 2, 1) * 0.5).astype("f")
        self.maps = h.maps68

    def compress(self, im, t):
        super().compress(im, t)
        # Reproyección y fuente local activas desde antes de la presión.
        k = self.k
        self.k += 1
        if k not in self.maps:
            n = self.n
            self.n = k - 1
            self.maps[k] = self.project()
            self.n = n
        src, light, flash, _ = self.maps[k]
        p = cv.remap(im, src, None, cv.INTER_LINEAR)[:, 0]
        if self.r["arm68"] == "apagado":
            fade = 0.11 / (1.0 + np.exp((k / self.r["fps"] - self.r["fade68"]) / 0.6))
            flash = flash + fade * self.spot[:, None]
        im[self.y, self.x] = p * light + flash

    def warpAffine(self, im, affine, size, **kwargs):
        self.n += 1
        return im

    def GaussianBlur(self, image, *a, **kw):
        y = cv.GaussianBlur(image, *a, **kw)
        if image.ndim == 3 and image.shape[-1] == 3:
            sec = self.meter / self.r["fps"]
            self.meter += 1
            c = self.r["phi62"]
            y *= np.exp(
                0.085 * np.sin(0.79 * sec + c) + np.array([0.04, -0.028, 0.02]) * np.cos(0.62 * sec - c)
            ).astype("f")
        return y


def one(seed):
    dst = ROOT / "reloj"
    cfg, h = scene(seed, "giro")
    h.maps68 = {}
    rng = np.random.default_rng([6809, seed])
    arm = ("suave", "intenso", "apagado")[seed % 3]
    cfg.update(
        arm68=arm,
        tilt=float(rng.uniform(3.0, 8.0)),
        shine62=0.045 if arm == "suave" else 0.32,
        peak62=float(rng.uniform(1.0, 14.0)),
        span62=float(rng.uniform(1.7, 4.8)),
        fade68=float(rng.uniform(8.0, 13.0)),
        spec=False,
        sweep=0.0,
        wb=0.0,
        pulse=0.0,
        flicker=0.0,
        auto=False,
        neighbor=False,
        move=0.0,
        roll51=0.0,
        zoom51=0.0,
        depth62=0.0,
        contact65=0.43,
    )
    slow = float(rng.uniform(6.3, 9.45))
    law = series("examen", seed)[0][1]
    rows = []
    rgb = []
    for j, (kind, T) in enumerate(
        zip(
            ("lento", "gemelo", "corto", "detenido", "nulo", "activo"),
            (slow, slow, 0.8 * slow, 0.8 * slow, slow, 11.4),
            strict=True,
        )
    ):
        key = sha256(f"68/reloj/{seed}/{j}".encode()).hexdigest()[:24]
        r = dict(
            cfg,
            key=key,
            case=kind,
            law61="nulo" if kind == "nulo" else law,
            virtual=T,
            goal=T if kind in ("lento", "corto") else None,
            limit61=0.105,
        )
        with (
            patch("motor65.field", signals),
            patch("motor65.Mechanics", FreeLight),
        ):
            meta, cam, (t, d) = render(dst / "clips", h, r, h, refine=True)
        assert cam.meter == cam.k == len(t), (cam.meter, cam.k, len(t))
        ii = samples(r["fps"], len(t))
        rgb.append(decode(dst / "clips" / (key + ".mp4"), ii))
        if j in (0, 2):
            first = d
        if j in (1, 3):
            k = int(np.flatnonzero(first != d)[0])
            assert np.array_equal(rgb[-2][ii < k], rgb[-1][ii < k])
        rows.append(
            dict(
                seed=seed,
                key=key,
                sha=meta["sha256"],
                condition=arm,
                case=kind,
                T=r["goal"],
                law=r["law61"],
                bits=-1,
                glove=bool(h.glove),
                fingers=h.n,
                start=r["start"],
                fps=r["fps"],
                release=r["release"],
                auto=False,
                crf=r["crf"],
                frames=len(ii),
            )
        )
    np.savez(dst / f"{seed}.npz", rgb=np.stack(rgb))
    save(dst / f"{seed}.json", rows)
    return seed


def bank():
    dst = ROOT / "reloj"
    (dst / "clips").mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(4, initializer=pool_init) as pool:
        for s in pool.map(one, [k for k in IDS if not (dst / f"{k}.json").exists()]):
            print(s, flush=True)
    rows = sum((read(dst / f"{s}.json") for s in IDS), [])
    save(ROOT / "reloj.json", rows)
    save(ROOT / "reloj-previo.json", [dict(key=r["key"], event=None) for r in rows])


def tracking():
    import torch
    from inferir67 import load

    from muestras68 import prepare

    torch.set_num_threads(2)
    with patch.dict(SETS, reloj=IDS), ProcessPoolExecutor(2) as pool:
        prepare("reloj", [load(k) for k in range(3)], pool)


def check():
    # Volver a crear un brazo aislado de cada mano al final de la secuencia factorial.
    rows = read(ROOT / "factores.json")
    results = []
    with TemporaryDirectory(dir=ROOT) as tmp:
        for i, seed in enumerate(SETS["factores"]):
            j = 2 * (15 - i % 15) + i % 2
            cfg, h, _, (kind, law, z, _), bits = list(design("factores", seed))[j]
            expected = rows[i * 32 + j]
            assert expected["bits"] == bits and expected["case"] == kind
            r = dict(
                cfg,
                case=kind,
                key=expected["key"],
                law61=law,
                virtual=z,
                goal=expected["T"],
                limit61=0.105,
            )
            with patch("motor65.field", signals), patch("motor65.Mechanics", Shade):
                meta, _, _ = render(Path(tmp), h, r, h, refine=True)
            assert expected["sha"] == meta["sha256"] == sha(Path(tmp) / (r["key"] + ".mp4"))
            results.append(r["key"])
    save(ROOT / "Independencia.json", results)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "crear":
            bank()
        elif name == "puntos":
            tracking()
        elif name == "comprobar":
            assert (HERE / "Politica.json").exists()
            check()
        else:
            raise ValueError(name)
