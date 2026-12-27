"""Visor autocontenido. Solo genera imágenes de las simulaciones de examen."""

import base64
import json

import cv2 as cv
import numpy as np

from camara558 import J, T, bank, prev, store, tiles, times
from optica559 import load
from paneles558 import HERE, WORK
from referencia559 import hue
from sellar562 import verify_predictions


def num(x):
    return None if not np.isfinite(x) else round(float(x), 4)


def series(x):
    return [num(v) for v in x]


def select(e):
    choice = []

    def add(mask, method, limit=1):
        n = 0
        for i in np.flatnonzero(mask)[np.argsort(method[mask], kind="stable")]:
            s = int(e["seed"][i])
            if s in [r[0] for r in choice]:
                continue
            choice.append((s, int(e["crf"][i]), str(e["group"][i])))
            n += 1
            if n >= limit:
                break

    main = (e["cut"] == 8) & e["visible"] & (e["y"] >= 6) & e["anatomy"]
    good = abs(e["pred"] - e["y"]) < 0.5
    delta = abs(e["estimate"] - e["y"])
    gl = np.isfinite(e["pred"])
    add(main & good, -e["both"])
    add(main & (e["both"] > 0.80), delta)
    add((e["cut"] == 8) & gl & (~e["visible"] | ~e["anatomy"] | ~good), -e["score"])
    add((e["cut"] == 8) & good, -e["score"])
    add(main & (e["both"] == 0), delta)
    add(main & (e["group"] == "suave"), -e["score"])
    add(main & ~gl, -delta)
    add(main & e["neighbor"].astype(bool), abs(e["y"] - 7.9))
    return choice


def image_data(s, j, r, m):
    pre = round(times(s)[0] * 30)
    movie = prev.frames(
        bank(s) / "clips" / (r["key"] + ".mp4"), round(r["start"] * 30) - pre, pre + 241
    )
    _, valid, x, y = tiles(movie, m, support=True)
    frames = []
    pos = np.load(store(s))["xy"][j, J, 84]
    for t in (0.6, 2.0, 4.0, 6.0, 7.0, 8.0):
        h = int(np.argmin(abs(T - t)))
        idx = int(np.argmin(abs(movie[2] - m["onset"] - t)))
        if abs(movie[2][idx] - m["onset"] - t) > 0.017:
            continue
        status, buf = cv.imencode(".jpg", movie[1][idx], [cv.IMWRITE_JPEG_QUALITY, 93])
        assert status
        xy = pos[h].round(2).tolist()
        dots = np.stack([x[valid[h]], y[valid[h]]], 1).tolist()
        frames.append(
            dict(time=t, xy=xy, dots=dots, img=base64.b64encode(buf).decode())
        )
    return frames


def get_data():
    verify_predictions()
    with np.load(HERE / "Examen562.npz") as f:
        e = dict(f)
    records = []
    for s, crf, group in select(e):
        rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
        _, _, meta = load(s)
        case = dict(group=group, seed=s, crf=crf, scene=rows[0]["light"], clips=[])
        for j, row in enumerate(rows):
            if row["crf"] != crf:
                continue
            observations = []
            picture = image_data(s, j, row, meta[j])
            for k in (6, 7, 8):
                with np.load(WORK / f"salidas/{group}-{k}.npz") as f:
                    index = np.flatnonzero(f["hands"] == s)[j]
                    m = f["observed"][index]
                    mask = m[:, 59] > 0.5
                    time = T[mask]
                    m = m[mask]
                    raw = hue(m[:, 36:39])
                    shaft = hue(m[:, 39:42])
                    scene = hue(m[:, 42:45])
                    scene[m[:, 45] == 0] = np.nan
                    evidence = f["nuisanceSeries"][index, mask]
                    evidence -= evidence[1]
                    pred = num(f["pred"][index])
                    estimator = num(f["estimate"][index])
                    shift = meta[j]["onset"] - times(s)[0]
                    level = np.asarray(row["recovery"] or [0.0] * 301)
                    frac = np.interp(time + shift, np.arange(301) / 30, level)
                    actual = bool(row["T"] is not None and row["T"] <= k)
                    control = row["case"] != "llega"
                    ref = (
                        (str(round(row["T"], 2)).replace(".", ",") + " s")
                        if actual
                        else ("Pendiente" if not control else "Sin cruce")
                    )
                    i = np.flatnonzero((e["id"] == row["key"]) & (e["cut"] == k)).item()
                    ok = (
                        pred is not None
                        and actual
                        and abs(pred - row["T"]) < 0.5
                        and bool(e["anatomy"][i])
                    )
                    verdict = (
                        "Abstención" if pred is None else "Acierto" if ok else "Error"
                    )
                    observations.append(
                        dict(
                            k=k,
                            time=series(time),
                            raw=series(raw),
                            shaft=series(shaft),
                            scene=series(scene),
                            nuisance=series(evidence),
                            latent=None
                            if row["case"] == "nula"
                            else series(frac * 100),
                            model=series(f["recoverySeries"][index, mask] * 100),
                            reference=ref,
                            pred=pred,
                            estimate=estimator,
                            verdict=verdict,
                            valid=int((m[:, 45] > 0).sum()),
                        )
                    )
            case["clips"].append(dict(pics=picture, cuts=observations))
        records.append(case)
    return dict(
        examples=records,
        summary={
            k: json.loads((HERE / "Resultados562.json").read_text())[k]["grupos"][
                "total"
            ]
            for k in ("6", "7", "8")
        },
    )


def matched():
    from nuevos562 import R

    assert "rB" in R
    s = json.loads((HERE / "Par562.json").read_text())["semilla"]
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
    a, b = rows[0], rows[3]
    pre = round(a["start"] * 30)
    movies = [
        cv.VideoCapture(
            str(bank(s) / "clips" / (r["key"] + ".mp4")),
            cv.CAP_FFMPEG,
            [cv.CAP_PROP_N_THREADS, 1],
        )
        for r in [a, b]
    ]
    out = []
    try:
        for j in range(pre + 271):
            if j - pre not in [215, 240, 244, 245, 252, 270]:
                assert all(m.grab() for m in movies)
                continue
            photos = [m.read()[1] for m in movies]

            def uri(img):
                p = cv.resize(img, (162, 288), interpolation=cv.INTER_AREA)
                return base64.b64encode(
                    cv.imencode(".jpg", p, [cv.IMWRITE_JPEG_QUALITY, 94])[1]
                ).decode()

            n = int(np.any(photos[0] != photos[1], axis=2).sum())
            out.append(
                dict(
                    t=(j - pre) / 30,
                    level=[r["recovery"][j - pre] * 100 for r in (a, b)],
                    pics=[uri(m) for m in photos],
                    difference=n,
                )
            )
    finally:
        for cap in movies:
            cap.release()
    assert [r["difference"] == 0 for r in out] == [
        True,
        True,
        True,
        False,
        False,
        False,
    ]
    return out


def compression():
    comparisons = json.loads((HERE / "Separacion562.json").read_text())
    pixels = json.loads((HERE / "Pares562.json").read_text())["porCorte"]
    rows = []
    for key, title, label in [
        ("0", "RGB", "Sin pérdida"),
        ("18", "CRF 18", "Compresión moderada"),
        ("28", "CRF 28", "Compresión fuerte"),
    ]:
        a = comparisons[key]["local"]
        b = pixels[key + "-8"]["lentosIdenticos"]["pares"]
        pos, eq, neg = a["mayor"], a["empate"], a["menor"]
        assert pos + eq + neg == a["pares"] == 100 and b <= eq
        rows.append(f"""<div class="code"><div><strong>{title}</strong><small>{label}</small></div>
        <div class="detail"><div aria-hidden="true" class="bar"><i style="width:{pos}%;background:var(--green)"></i><i style="width:{eq}%;background:#b9c8cb"></i><i style="width:{neg}%;background:var(--rust)"></i></div>
        <div class="hint"><span class="key">{pos} correctos</span> · <span class="equal">{eq} empates</span> · <span class="inverted">{neg} invertidos</span></div></div>
        <div class="identical"><strong>{b} / 100</strong><small>Pares idénticos</small></div></div>""")
    return "".join(rows)


if __name__ == "__main__":
    data = get_data()
    data["pair"] = matched()
    html = (
        (HERE / "visor.html.in")
        .read_text()
        .replace("@@COMPRESION@@", compression())
        .replace(
            "/*DATOS*/",
            json.dumps(
                data, separators=(",", ":"), ensure_ascii=False, allow_nan=False
            ),
        )
    )
    (HERE / "Capilar562.html").write_text(html)
    print(len(data["examples"]), "pares", len(html), "bytes")
