"""Prueba externa de óptica, sobre originales ya codificados. Sin modelos de lectura."""

import os
import hashlib
import json
from pathlib import Path
import argparse
import time

import cv2 as cv
import numpy as np
from banco51 import transport
from banco64 import geometry
from banco68 import Shade
from banco74 import series
from camara79 import frames, writer

ROOT = Path(__file__).resolve().parents[2] / "build" / "r80"
DEST = ROOT / "optica"
ARMS = ("codec", "normal", "estres")
SEEDS = [
    (name, start + j)
    for j in range(8)
    for name, start in [("examen", 3630001), ("replica", 3631001)]
]
LINEAR = (np.arange(256, dtype="f") / 255) ** 2.2
cv.setNumThreads(1)


def save(path, rows):
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(
        json.dumps(rows, allow_nan=False, ensure_ascii=False, indent=1) + "\n"
    )
    tmp.replace(path)


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def texture(h, seed):
    """Textura procedural en la superficie material UV de 65, fuera del operador."""
    rng = np.random.default_rng([80, seed, 14])
    mask = (h.owner == h.target).astype("uint8")
    inside = cv.distanceTransform(mask, cv.DIST_L2, 3)
    u, v = h.p65["uv"].transpose(2, 0, 1)
    x = u - 0.5
    phase = rng.uniform(-np.pi, np.pi)
    pos = rng.uniform(1.03, 1.38)
    y = (
        v
        - pos
        + 0.13 * x * x
        + rng.uniform(-0.12, 0.12) * x
        + 0.015 * np.sin(x * 10 + phase)
    )
    # Segundo pliegue curvo y reborde. El pliegue original del atlas se conserva.
    depth = rng.uniform(0.040, 0.110)
    fold = depth * (
        0.26 * np.exp(-(((y + 0.042) / 0.025) ** 2))
        - np.exp(-((y / 0.022) ** 2))
        - 0.38 * np.exp(-(((y - 0.068) / 0.017) ** 2))
    )
    ridge = np.sin(
        2 * np.pi * rng.uniform(9, 15) * np.hypot(x + 0.04, 0.77 * (v - 0.43))
        + 0.8 * np.sin(11 * x + phase)
    )
    grains = cv.GaussianBlur(rng.standard_normal((320, 80), dtype="f"), (0, 0), 2.1)
    grains = cv.remap(
        grains,
        (u * 80).astype("f"),
        (v * 80).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    out = fold + (0.018 * ridge + 0.120 * grains) * np.exp(-(((v - 0.55) / 0.69) ** 2))
    out *= np.clip((inside - 1) / 2.0, 0, 1)
    return cv.GaussianBlur(out.astype("f"), (0, 0), 0.65), float(pos), float(depth)


def relief(r, h, seed):
    """Una realización por mano. Aplicar la misma a los gemelos de cada brazo."""
    tex, pos, depth = texture(h, seed)
    camera = Shade(r, h)
    assert camera.active and r["fps"] == 30
    camera.refine = True
    g = geometry(h, h.rest)
    assert g is not None
    rows, cols = tex.shape
    times = np.arange(-round(r["start"] * 30), 301) / 30
    rng = np.random.default_rng([80, seed, 39])
    angle = rng.uniform(0.45, 1.65)
    ph = rng.uniform(0, 2 * np.pi)
    # Gradiente suave de sombra móvil independiente de la retirada y del resultado.
    yy, xx = np.indices(tex.shape, dtype="f")
    diag = (xx / cols - 0.5) * np.cos(angle) + (yy / rows - 0.5) * np.sin(angle)
    masks = np.empty((len(times), rows, cols), dtype="f")
    for i, t in enumerate(times):
        atlas = tex.copy()
        elapsed = t + r["pressure"] - 1.6
        sec = t if t >= 0 else min(elapsed, -0.001)
        if sec > -1.6:
            shift, _, _, _ = camera.inverse(sec)
            atlas[camera.y, camera.x] = cv.remap(
                tex, (camera.orig + shift)[:, None], None, cv.INTER_LINEAR
            )[:, 0]
        occ = np.clip(
            max((-r["pressure"] - 0.07 - t) / 0.39, t / r["release"]), 0.0, 1.0
        )
        if occ < 1:
            block = np.zeros_like(atlas)
            block.ravel()[h.operator(occ)[0]] = 1.0
            # El borde tampoco debe imprimir pliegues sobre el guante.
            atlas *= 1.0 - cv.dilate(block, np.ones((3, 3), "uint8"))
        if t > 0:
            if r["tilt"] or r["shine62"]:
                camera.n = round(t * 30) - 1
                xyz = camera.project()[0]
                atlas[camera.y, camera.x] = cv.remap(atlas, xyz, None, cv.INTER_LINEAR)[
                    :, 0
                ]
            atlas = cv.warpAffine(
                atlas,
                transport(r, t).astype("f"),
                (cols, rows),
                borderMode=cv.BORDER_REPLICATE,
            )
        sweep = 0.39 * np.sin(i / 30 * 0.91 + ph)
        shadow = np.exp(-(((diag - sweep) / 0.19) ** 2))
        masks[i] = atlas - 0.12 * shadow
    return masks, dict(
        positionUV=pos,
        foldDepth=depth,
        phase=float(ph),
        angle=float(angle),
        diameter=float(g["d"]),
    )


class Mobile:
    """Cámaras con control causal y respuesta tonal distinta. Entrada y salida BGR."""

    def __init__(self, seed, stress):
        self.stress = stress
        rng = np.random.default_rng([80, seed, 91])
        self.lampPhase = rng.uniform(-np.pi, np.pi)
        self.speed = rng.uniform(0.65, 1.35)
        self.illuminant = np.array(
            [0.98, 1.15, 1.92] if stress else [1.0, 1.03, 1.12], "f"
        ) * rng.uniform(0.92, 1.13)
        self.gain = 1.28 if stress else 1.12
        self.wb = np.ones(3, "f")
        self.lag = (0.61 if stress else 0.34) * rng.uniform(0.80, 1.25)
        self.prev = None
        self.tail = 1.0 if stress else rng.uniform(0.65, 0.79)
        self.rng = np.random.default_rng([80, seed, 71])
        k = self.tail
        values = np.arange(8193, dtype="f") / 2048
        if not stress:
            values = np.minimum(values, k) + (1 - k) * (
                1 - np.exp(-np.maximum(0.0, values - k) / (1 - k))
            )
        # Curva tonal con contraste de medios tonos, seguida por cuantización.
        code = np.clip(values, 0, 1) ** (1 / 2.2)
        self.tone = np.rint(
            255 * (code + 0.28 * code * (1.0 - code) * (2 * code - 1))
        ).astype("uint8")
        self.nclip = np.zeros(3, dtype=np.int64)
        self.n = 0

    def __call__(self, img, i, field):
        phase = i * self.speed / 30 + self.lampPhase
        strength = 1.0 if self.stress else 0.40
        flicker = 1.0 + strength * (0.112 * np.sin(phase) + 0.037 * np.sin(phase * 7.7))
        # Fuente no neutra cuya temperatura cambia con el tiempo.
        tint = strength * 0.080 * np.sin(phase * 0.72)
        light = flicker * self.illuminant * np.array([1.0 + tint, 1.0, 1.0 - tint], "f")
        # Iluminación local en intensidad lineal antes del recorte, sin promediar el tejido.
        sensor = cv.LUT(img, LINEAR)
        illumination = 1.0 + field * (1.20 if self.stress else 0.75)
        sensor = cv.multiply(sensor, cv.merge([illumination] * 3))
        measure = sensor[::6, ::6].mean(axis=(0, 1)) * light
        cv.multiply(
            sensor, (*(light * self.wb * self.gain).astype(float).tolist(), 0.0), sensor
        )
        # El fotómetro solo puede actuar desde el siguiente cuadro.
        gray = measure @ np.array([0.0722, 0.7152, 0.2126])
        goal = np.clip(
            (0.27 if self.stress else 0.18) / max(gray, 0.015),
            0.85,
            1.95 if self.stress else 1.65,
        )
        self.gain += (goal - self.gain) * (1.0 - np.exp(-1 / (30 * self.lag)))
        desired = np.clip(
            (measure.mean() / np.maximum(0.01, measure)) ** 0.09, 0.91, 1.09
        )
        self.wb += (desired - self.wb) * (1.0 - np.exp(-1 / (30 * 0.82)))
        if self.stress:
            for j, a in enumerate(cv.split(sensor)):
                self.nclip[j] += cv.countNonZero(cv.compare(a, 1.0, cv.CMP_GE))
        self.n += img.shape[0] * img.shape[1]
        pixels = self.tone[np.rint(sensor * 2048).clip(0, 8192).astype(np.uint16)]
        # Reducción temporal solo con diferencias pequeñas y nitidez local tipo móvil.
        if self.prev is not None:
            mask = cv.inRange(cv.absdiff(pixels, self.prev), (0, 0, 0), (6, 6, 6))
            mix = cv.addWeighted(pixels, 0.72, self.prev, 0.28, 0.0)
            cv.copyTo(mix, mask, pixels)
        self.prev = pixels
        low = cv.GaussianBlur(pixels, (5, 5), 1.0)
        gain = 0.42 if self.stress else 0.24
        out = cv.addWeighted(pixels, 1.0 + gain, low, -gain, 0.0)
        noise = self.rng.standard_normal(field.shape, dtype="f")
        noise = np.rint(noise * (1.50 if self.stress else 0.70)).astype("int16")
        return cv.add(out, cv.merge([noise] * 3), dtype=cv.CV_8U)


def process(name, seed, meta, masks):
    path = ROOT / name / "clips" / (meta["key"] + ".mp4")
    assert sha(path) == meta["sha"]
    keys = {
        arm: hashlib.sha256(
            ("80camera/" + meta["key"] + "/" + arm).encode()
        ).hexdigest()[:24]
        for arm in ARMS
    }
    outputs = {a: DEST / "clips" / (k + ".mp4") for a, k in keys.items()}
    processors = {a: Mobile(seed, a == "estres") for a in ARMS[1:]}
    writers = {}
    try:
        for i, im in frames(path):
            if i == 0:
                h, w = im.shape[:2]
                assert masks.shape[1:] == (h, w)
                writers = {a: writer(out, w, h) for a, out in outputs.items()}
            writers["codec"].stdin.write(im.tobytes())
            for arm, cam in processors.items():
                writers[arm].stdin.write(cam(im, i, masks[i]).tobytes())
        assert i + 1 == len(masks)
    finally:
        for proc in writers.values():
            proc.stdin.close()
        assert not any([proc.wait() for proc in writers.values()])
    rows = []
    for a in ARMS:
        info = {k: meta[k] for k in ("T", "start", "seed", "mode", "glove")}
        rows.append(
            dict(
                info,
                key=keys[a],
                paired=meta["key"],
                name=name,
                arm=a,
                sha=sha(outputs[a]),
            )
        )
    st = processors["estres"]
    return rows, (st.nclip[::-1] / st.n).tolist()


def run(name, seed):
    file = DEST / (str(seed) + ".json")
    if file.is_file():
        return
    src = ROOT / name / (str(seed) + ".json")
    if not src.is_file():
        raise FileNotFoundError(src)
    meta = json.loads(src.read_text())[:2]
    assert meta[0]["T"] and meta[1]["T"] is None
    it = series(name, seed)
    r, h, _, _ = next(it)
    q = next(it)[0]
    for a, b in zip((r, q), meta, strict=True):
        assert a["key"] == b["key"] and a["start"] == b["start"] and a["goal"] == b["T"]
    for k in (
        "start",
        "release",
        "pressure",
        "tilt",
        "phi62",
        "depth62",
        "zoom51",
        "roll51",
    ):
        assert q[k] == r[k]
    masks, atlas = relief(r, h, seed)
    rows = []
    clip = []
    for src in meta:
        output, diag = process(name, seed, src, masks)
        clip.append(diag)
        rows.extend(output)
    save(file, dict(rows=rows, clipStressRGB=clip, atlas=atlas))


def merge():
    allrows = []
    for _, seed in SEEDS:
        path = DEST / (str(seed) + ".json")
        if not path.exists():
            return
        allrows.extend(json.loads(path.read_text())["rows"])
    assert len(allrows) == len(set(r["key"] for r in allrows)) == 96
    save(ROOT / "optica.json", allrows)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--worker", type=int, choices=[0, 1])
    a = args.parse_args()
    (DEST / "clips").mkdir(parents=True, exist_ok=True)
    for idx, (name, seed) in enumerate(SEEDS):
        if a.worker is not None and idx % 2 != a.worker:
            continue
        t = time.monotonic()
        run(name, seed)
        print(name, seed, round(time.monotonic() - t, 2), flush=True)
    merge()
