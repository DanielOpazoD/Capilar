"""Ilustraciones seleccionadas solo después de puntuar. Todos los píxeles proceden del simulador."""

import base64
import json

import cv2 as cv
import numpy as np

from campos552 import HERE, WORK, bank
from evaluar556 import MODES, read
from matrices552 import prepared, times
from nivel552 import T, average, regional


def photo(video, t):
    video.set(cv.CAP_PROP_POS_FRAMES, round(30 * t))
    ok, a = video.read()
    assert ok
    h, w = a.shape[:2]
    a = cv.resize(a, (210, round(h * 210 / w)), interpolation=cv.INTER_AREA)
    ok, b = cv.imencode(".jpg", a, [cv.IMWRITE_JPEG_QUALITY, 86])
    assert ok
    return base64.b64encode(b).decode()


def one(groups, k, i):
    d = groups[k]
    short = d["corto"]
    s = int(short["seed"][i])
    idx = int(i % 9)
    b = bank(s)
    row = json.loads((b / f"meta/{s}.json").read_text())[idx]
    assert row["key"] == short["id"][i]
    z, a, m = prepared(s)
    t0 = m[idx]["onset"]
    gap = t0 - times(s)[0]
    signal = average(z)[idx]
    c, w = regional(z)
    video = cv.VideoCapture(
        str(b / f"clips/{row['key']}.mp4"), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
    )
    with np.load(b.parent / f"masks/{s}.npz") as geo:
        masks, steps = geo["masks"], geo["steps"]
    with np.load(WORK / f"camara/{s}.npz") as info:
        points = info["xy"][idx]
    wins = []
    for mode in MODES:
        v = d[mode]
        y = v["pred"][i]
        cut = v["cut"][i]
        j = np.flatnonzero(T <= v["end"][i] + 1e-6)[-1]
        weight = w[idx, j]
        mask = masks[np.argmin(abs(steps - 30 * cut))]
        contour = max(
            cv.findContours(
                (mask == 0).astype("uint8"), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE
            )[0],
            key=cv.contourArea,
        )
        outline = cv.approxPolyDP(contour, 0.7, True).reshape(-1, 2)
        outline = (outline + 0.5) * (108 / mask.shape[1])
        center = points[j, 84] + 0.5
        card = dict(
            referencia=" ".join("%.1f,%.1f" % tuple(p) for p in outline),
            sitio=[round(float(u), 2) for u in center],
            modo=mode,
            tope=round(cut, 3),
            t=float(y) if np.isfinite(y) else None,
            motivo=str(v["reason"][i]),
            estabilidad=bool(v["equivalent"][i]),
            n=int(j + 1),
            imagen=photo(video, row["start"] + cut),
            niveles=[
                round(float(v["forecastZones"][i, h]), 3) if weight[h] > 0 else None
                for h in range(9)
            ],
            zonas=[
                round(float(c[idx, j, h]), 3) if weight[h] > 0 else None
                for h in range(9)
            ],
        )
        wins.append(card)
    video.release()
    return dict(
        serie=k,
        mano=s,
        codec=int(row["crf"]),
        clase=row["case"],
        t90=row["T"],
        limite=row["limit"],
        tiempo=np.round(T + gap, 4).tolist(),
        color=np.round(signal.astype(float), 3).tolist(),
        real=[round(a * 100, 3) for a in row["recovery"][::3]],
        ventanas=wins,
    )


def build():
    groups = read()
    cases = []
    index = np.argmax(groups["pausa"]["stress"]["gemelos"]) * 9 + 1
    cases.append(
        dict(
            titulo="Pausa y reanudación",
            a=one(groups, "pausa", index),
            b=one(groups, "pausa", index + 3),
        )
    )
    for k in ["control", "replica", "lentos"]:
        v = groups[k]["corto" if k != "lentos" else "8"]
        positive = (v["case"] == "llega") & v["visible"]
        if k == "lentos":
            positive &= v["y"] >= 6.0
        new = np.isfinite(v["pred"]) & (v["reason"] != "544")
        choose = np.flatnonzero(positive & new)
        if not len(choose):
            choose = np.flatnonzero(positive & (v["crf"] == 18))
        i = int(choose[0])
        cases.append(
            dict(
                titulo={
                    "control": "Primera serie",
                    "replica": "Réplica",
                    "lentos": "Recuperación lenta",
                }[k],
                a=one(groups, k, i),
                b=one(groups, k, i + 3),
            )
        )
    (HERE / "Ejemplos556.json").write_text(
        json.dumps(cases, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )


if __name__ == "__main__":
    build()
