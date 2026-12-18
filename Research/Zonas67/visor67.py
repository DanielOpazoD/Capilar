"""Reproducción local de coordenadas, color y errores. Las imágenes personales quedan en el Mac."""

import argparse
import base64
import json
import os
import secrets
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
import torch

from banco67 import HERE, OUT, ROOT, sha
from inferir67 import load, run
from relevo67 import read
from trayectoria67 import clock, retrospective


def encode(im):
    ok, pic = cv.imencode(
        ".jpg", cv.resize(im, (180, 320), interpolation=cv.INTER_AREA), [cv.IMWRITE_JPEG_QUALITY, 88]
    )
    assert ok
    return base64.b64encode(pic).decode("ascii")


def small(a):
    return np.round(a.astype(float), 4).tolist()


def item(imgs, z, q, t, xy):
    start, k, p = retrospective(q, z, t)
    raw = p[:, :, :2].copy()
    if start is not None:
        p[t >= start + 0.5, :, :2] = xy[t >= start + 0.5]
    return dict(start=start, t=small(t), frames=imgs, p=small(p[:, :, :5]), raw=small(raw), found=k)


def personal(path):
    c = cv.VideoCapture(str(path))
    if not c.isOpened():
        raise ValueError("Archivo ilegible")
    ts = []
    x = []
    frames = []
    try:
        while len(ts) < 64:
            ok, frame = c.read()
            if not ok:
                break
            t = c.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if not np.isfinite(t) or (ts and t <= ts[-1]):
                raise ValueError("Las fechas del video no son crecientes.")
            if t >= 16.0:
                break
            if t + 1.0e-6 < len(ts) / 4:
                continue
            h, w = frame.shape[:2]
            if abs(w / h - 9 / 16) > 0.04:
                raise ValueError("Usa una toma vertical 9:16.")
            ts.append(t)
            frames.append(encode(frame))
            x.append(cv.resize(frame, (48, 80), interpolation=cv.INTER_AREA))
    finally:
        c.release()
    if len(ts) < 6:
        raise ValueError("Hay muy pocos fotogramas para inspeccionar la retirada.")
    z, q = run([load(k) for k in range(3)], np.stack(x)[None])
    from registro67 import register

    xy, _ = register(np.stack(x), z[0], q[0], np.array(ts))
    a = item(frames, z[0], q[0], np.array(ts), xy)
    a["covered"] = bool(z[0, :, :2, :, 2].mean() < 0.55)
    a["caption"] = "Video local"
    return a


def example(name, row, caption):
    rows = read(ROOT / f"{name}.json")
    i = next(j for j, v in enumerate(rows) if v["key"] == row["key"])
    seed = row["seed"]
    r = rows[i]
    j = i % 6
    path = ROOT / name / "clips" / (r["key"] + ".mp4")
    assert sha(path) == r["sha"]
    with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as f:
        y = f["z"][j]
        truth = f["g"][j]
    with np.load(ROOT / "pred" / f"{seed}.npz", allow_pickle=False) as f:
        z, q = f["z"][j], f["q"][j]
    t = clock(len(z[0]), r["fps"])
    take = np.rint(t * r["fps"]).astype(int)
    frames = []
    c = cv.VideoCapture(str(path))
    for k in range(take[-1] + 1):
        assert c.grab()
        if k in take:
            ok, im = c.retrieve()
            assert ok
            frames.append(encode(im))
    c.release()
    assert len(frames) == len(t)
    a = item(frames, z, q, t, np.load(ROOT / "anclas" / f"{seed}.npy", allow_pickle=False)[j])
    a.update(
        gt=small(y),
        gtStart=r["start"],
        release=r["release"],
        caption=caption,
        seed=seed,
        glove=r["glove"],
        truth=small(truth[:, 2]),
        T=r["T"],
        kind=r["case"],
        base=row["base"]["seconds"],
        value=row["zonas"]["seconds"],
        first=row["first"]["seconds"],
        at=row["at"],
        new=row["new"],
        error=row["zonas"]["error"],
        fp=row["zonas"]["fp"],
        fork=r.get("fork"),
        group=name,
    )
    return a


def examples():
    bank = {k: read(ROOT / (k + "-conservadas.json")) for k in ("examen", "camara", "replica")}
    allslow = [(k, r) for k, v in bank.items() for r in v if r["case"] == "lento"]
    chosen = []

    def add(k, r, label):
        if not any(a["key"] == r["key"] for _, a, _ in chosen):
            chosen.append((k, r, label))

    k, r = next(((k, r) for k, r in allslow if r["new"] and r["zonas"]["hit"]), allslow[0])
    add(k, r, "Lento recuperado" if r["new"] and r["zonas"]["hit"] else "Relleno lento")
    add(
        k,
        next(x for x in bank[k] if x["seed"] == r["seed"] and x["case"] == "gemelo"),
        "Misma mano · detenido al 89,5 %",
    )
    for name, condition, label in [
        ("examen", lambda x: x["first"]["fp"] and not x["zonas"]["fp"], "Falso positivo evitado"),
        ("examen", lambda x: x["base"]["fp"], "Falso positivo que persiste"),
        ("replica", lambda x: x["new"] and x["zonas"]["hit"], "Acierto en la réplica"),
        ("camara", lambda x: x["newFP"], "Fallo en la otra cámara"),
        ("examen", lambda x: x["new"] and not x["zonas"]["hit"], "Error de tiempo"),
        (
            "examen",
            lambda x: (
                x["case"] == "lento" and x["condition"] == "giro" and x["glove"] and x["fingers"] == 3
            ),
            "Giro y guante",
        ),
        (
            "camara",
            lambda x: x["case"] == "lento" and x["T"] > 9 and x["zonas"]["seconds"] is None,
            "Muy lento sin lectura",
        ),
        ("camara", lambda x: x["case"] == "activo", "Activo al terminar"),
        ("examen", lambda x: x["case"] == "nulo", "Sin cambio de absorción"),
    ]:
        v = next((x for x in bank[name] if condition(x)), None)
        if v:
            add(name, v, label)
    return [example(k, r, c) for k, r, c in chosen]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--video", type=Path)
    p.add_argument("--elegir", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(3)
    if args.elegir:
        dialog = 'POSIX path of (choose file with prompt "Elige un video vertical del pulpejo para examinar las zonas en este Mac." of type {"public.movie"})'
        proc = subprocess.run(["osascript", "-e", dialog], capture_output=True, text=True)
        if proc.returncode:
            return
        args.video = Path(proc.stdout.strip())
    if args.video:
        cases = [personal(args.video.expanduser().resolve(strict=True))]
        results = None
        folder = ROOT / "privados"
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = folder / ("Zonas-" + secrets.token_hex(4) + ".html")
    else:
        cases = examples()
        results = read(HERE / "Resultados.json")
        dest = OUT / "Laboratorio.html"
    obj = json.dumps(
        dict(cases=cases, results=results), ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    html = (HERE / "visor.html").read_text().replace("/*DATA*/", obj)
    if args.video:
        with os.fdopen(
            os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w", encoding="utf-8"
        ) as f:
            f.write(html)
    else:
        dest.write_text(html)
    print(dest, len(cases), flush=True)
    if args.elegir:
        subprocess.run(["open", str(dest)], check=True)


if __name__ == "__main__":
    main()
