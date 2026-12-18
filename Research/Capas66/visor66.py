"""Visor sin servidor de las estimaciones de Capilar 66 y, en el banco, de la referencia simulada."""

import argparse
import base64
import json
import secrets
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
import torch

from capas66 import HERE, OUT, ROOT, sha
from inferir66 import infer, load
from oraculo66 import target_maps


def encoded(x):
    return base64.b64encode(x).decode("ascii")


def photo(pic):
    return encoded(cv.imencode(".jpg", pic, [cv.IMWRITE_JPEG_QUALITY, 88])[1])


def layer(m):
    return encoded(np.ascontiguousarray(np.rint(m * 255).clip(0, 255), np.uint8).tobytes())


def count(y):
    v = y[:, 6].reshape(len(y), -1)
    return np.round(np.partition(v, -12, axis=1)[:, -12:].mean(1) * 100, 3).tolist()


def example(r, index, seed):
    folder = ROOT / "examen"
    path = folder / "clips" / (r["key"] + ".mp4")
    assert sha(path) == r["sha"]
    with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
        truth = target_maps(f["y"][index])
        t = f["g"][index, :, 1].astype(float)
    with np.load(ROOT / "pred" / f"{seed}.npz", allow_pickle=False) as f:
        pred = (f["m1"][index].astype("f") + f["m2"][index].astype("f")) / 510.0
    c = cv.VideoCapture(str(path))
    frames = []
    ids = [round(j * r["fps"] / 4) for j in range(len(t))]
    for k in range(ids[-1] + 1):
        assert c.grab()
        if k in ids:
            ok, p = c.retrieve()
            assert ok
            frames.append(photo(p))
    c.release()
    assert len(frames) == len(t) == len(pred)
    return dict(
        times=t.tolist(),
        frames=frames,
        pred=layer(pred),
        truth=layer(truth),
        signal=count(pred),
        known=count(truth),
        glove=r["glove"],
        kind=r["case"],
        T=r["T"],
        start=r["start"],
        release=r["release"],
        condition=r["condition"],
        seed=seed,
        before=r["base"]["seconds"],
        after=r["red"]["seconds"],
        fp=r["base"]["fp"],
        held=r["held"],
    )


def cases():
    rows = json.loads((ROOT / "examen-lecturas.json").read_text())
    # Primera mano elegible con cada condición. No se selecciona por el éxito del lector.
    hands = [rows[j : j + 6] for j in range(0, len(rows), 6)]
    items = []
    for j, glove, stage in [
        (0, False, "usual"),
        (2, True, "giro"),
        (3, True, "giro"),
        (1, True, "usual"),
        (4, False, "usual"),
        (5, False, "usual"),
    ]:
        r = next(
            g[j]
            for g in hands
            if g[j]["glove"] == glove and g[j]["condition"] == stage and g[j]["fingers"] == 3
        )
        items.append(example(r, j, r["seed"]))
    # Dos fallos del lector elegidos por desenlace para inspección, sin ajustar la regla.
    for blocked in (True, False):
        i, r = next((i, r) for i, r in enumerate(rows) if r["base"]["fp"] and r["held"] == blocked)
        item = example(r, i % 6, r["seed"])
        item.update(review=True, risk=r["risk"], decision=r["at"] - r["start"])
        items.append(item)
    return items


def local(path):
    """Mantener la relación de aspecto. El ensayo se entrenó con tomas verticales 9:16."""
    c = cv.VideoCapture(str(path))
    if not c.isOpened():
        raise ValueError("No se pudo leer el video.")
    sequence = []
    frames = []
    ts = []
    last = -1.0
    while len(ts) < 64:
        ok, img = c.read()
        if not ok:
            break
        t = c.get(cv.CAP_PROP_POS_MSEC) * 0.001
        if not np.isfinite(t) or t <= last:
            raise ValueError("Se necesitan marcas de tiempo crecientes.")
        last = t
        if t + 1.0e-6 < len(ts) / 4:
            continue
        if t >= 16.0:
            break
        h, w = img.shape[:2]
        if abs(w / h - 9 / 16) > 0.04:
            raise ValueError("Este prototipo requiere una grabación vertical 9:16.")
        frames.append(photo(cv.resize(img, (180, 320), interpolation=cv.INTER_AREA)))
        sequence.append(cv.resize(img, (48, 80), interpolation=cv.INTER_AREA))
        ts.append(t)
    c.release()
    if len(ts) < 5:
        raise ValueError("No se reunieron suficientes fotogramas.")
    x = np.stack(sequence)[None]
    m = sum(infer(load(k), x)[0][0] for k in (1, 2)) * 0.5
    from inicio66 import risk

    # Detectar el contacto inicial con la variante que no depende de una imagen de reposo.
    still = infer(load(0), x)[0][0]
    screen = still[None, :, 1]
    return dict(
        suspect=bool(risk(screen)[0]),
        times=ts,
        frames=frames,
        pred=layer(m),
        truth=None,
        still=layer(still),
        signal=count(m),
        known=count(still),
        kind="local",
    )


def write(dest, data, report=None):
    obj = json.dumps(
        dict(cases=data, report=report), ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )
    content = (HERE / "visor.html").read_text().replace("/*DATA*/", obj)
    if report is None:
        # Crear el archivo de imágenes personales con permiso privado desde el primer byte.
        import os

        with os.fdopen(
            os.open(dest, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600), "w", encoding="utf-8"
        ) as f:
            f.write(content)
    else:
        dest.write_text(content, encoding="utf-8")
    print("Visor", dest, dest.stat().st_size, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--video", type=Path)
    p.add_argument("--elegir", action="store_true")
    p.add_argument("--carpeta", type=Path)
    args = p.parse_args()
    torch.set_num_threads(3)
    if args.elegir:
        dialog = 'POSIX path of (choose file with prompt "Elige un video vertical del pulpejo. El análisis es local." of type {"public.movie"})'
        proc = subprocess.run(["osascript", "-e", dialog], capture_output=True, text=True)
        if proc.returncode:
            return
        args.video = Path(proc.stdout.strip())
    if args.video:
        path = args.video.expanduser().resolve(strict=True)
        assert path.is_file()
        folder = args.carpeta or ROOT / "privados"
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = folder / ("Mapas-" + secrets.token_hex(4) + ".html")
        write(dest, [local(path)])
        if args.elegir:
            subprocess.run(["open", str(dest)], check=True)
    else:
        report = json.loads((HERE / "Resultados.json").read_text())
        write(OUT / "Laboratorio.html", cases(), report)


if __name__ == "__main__":
    main()
