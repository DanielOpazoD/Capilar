"""Construir un laboratorio local exclusivamente a partir de MP4 simulados y predicciones congeladas."""

import base64
import json

import cv2 as cv
import numpy as np
from relevo67 import read

from banco68 import HERE, OUT, ROOT, samples, sha

CHOICES = [
    ("factores", 2508006, 0, "La misma mano, 16 iluminaciones", 7.55),
    ("examen", 2505102, 2, "Un cruce recuperado", 2.85),
    ("camara", 2506002, 2, "Una estimación demasiado corta", 2.90),
    ("examen", 2505046, 0, "Un falso positivo heredado", 8.28),
    ("desafio", 2507039, 2, "Giro intenso con sombra", 4.30),
]


def encoded(k, row, start):
    path = ROOT / k / "clips" / (row["key"] + ".mp4")
    assert sha(path) == row["sha"]
    c = cv.VideoCapture(str(path))
    assert c.isOpened()
    indices = samples(row["fps"], int(c.get(cv.CAP_PROP_FRAME_COUNT)))[start:]
    out = []
    for i in range(int(indices[-1]) + 1):
        assert c.grab()
        if i in indices:
            ok, frame = c.retrieve()
            assert ok
            ok, buf = cv.imencode(".jpg", frame, [cv.IMWRITE_JPEG_QUALITY, 82])
            assert ok
            out.append(base64.b64encode(buf).decode("ascii"))
    c.release()
    assert len(out) == len(indices)
    return out


def small(x):
    return np.round(np.asarray(x, dtype=float), 2).tolist()


def example(k, seed, first, title, at):
    trial = [v for v in read(ROOT / f"{k}-lecturas.json") if v["seed"] == seed]
    with (
        np.load(ROOT / k / f"{seed}.npz") as gt,
        np.load(ROOT / f"puntos/{seed}.npz") as p,
        np.load(ROOT / f"color/{seed}.npz") as net,
    ):
        data = []
        g = gt["g"]
        clean = gt["clean"]
        pix = p["pix"][:, :, :13]
        rest = p["rest"][:, :13]
        points = p["xy"]
        start = p["start"]
        visible = p["visible"] > 0.55
        base = net["base"].mean(1)[:, 0]
        delta = net["delta"].mean(1)
        for j in range(first, 32 if k == "factores" else first + 2):
            r = trial[j]
            assert p["ok"][j]
            t = g[j, :, 1]
            i = int(np.searchsorted(t, -0.001))
            law = r["case"]
            assert law in ("lento", "gemelo", "corto", "detenido")
            visible[j] &= (t + r["start"] - start[j] >= 0.60)[:, None] & (
                t + r["start"] - start[j] <= 10.0
            )[:, None]
            frames = encoded(k, r, i)
            assert len(frames) == len(t[i:])
            data.append(
                dict(
                    t=small(t[i:]),
                    v=visible[j, i:].astype(int).tolist(),
                    frames=frames,
                    xyz=small(points[j, i:]),
                    raw=small(pix[j, i:]),
                    ref=small(rest[j]),
                    clean=small(clean[j, i:]),
                    ideal=small(clean[j, 0]),
                    correction=small(delta[j, i:]),
                    base=small(base[j]),
                    truth=r["T"],
                    prior=r["base"]["seconds"],
                    proposal=r["color"]["seconds"],
                    fp=r["color"]["fp"],
                    err=r["color"]["error"],
                    estimateAt=r["at"] - r["start"] if r["at"] else None,
                )
            )
    return dict(name=title, seed=seed, at=at, lab=k == "factores", glove=trial[0]["glove"], data=data)


def build():
    cv.setNumThreads(1)
    res = read(HERE / "Resultados.json")
    examples = [example(*v) for v in CHOICES]
    contents = dict(
        examples=examples,
        stats=res["overall"]["total"],
        effects=res["optics"]["effects"],
        active=res["recommend"],
    )
    text = json.dumps(contents, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    doc = (HERE / "visor.html").read_text()
    assert doc.count("/*DATOS*/") == 1
    path = OUT / "Laboratorio.html"
    path.write_text(doc.replace("/*DATOS*/", text))
    print(path, path.stat().st_size)


if __name__ == "__main__":
    build()
