"""Visor sin red de casos simulados. Las etiquetas de verdad no se suministran al lector."""

import base64
import csv
import json

import cv2 as cv
import numpy as np

from banco65 import KINDS, make_cases
from datos65 import HERE, OUT, ROOT, signature
from motor65 import locked
from piel65 import ARMS, plate


def encoded(name, key):
    p = ROOT / name / "clips" / (key + ".mp4")
    return base64.b64encode(p.read_bytes()).decode("ascii")


def selection(name):
    rows = json.loads((ROOT / (name + ".json")).read_text())
    with (ROOT / (name + "-lecturas.csv")).open() as f:
        score = {v["key"]: v for v in csv.DictReader(f)}
    src = ROOT / name / "clips"
    by = {(r["case"], r["seed"], r["arm"]): r for r in rows}
    keys = ["rapido", "lento", "detenido", "nulo", "dobleTiempo"]
    picks = []
    for j, k in enumerate(keys):
        # Sin acceder a decisiones para elegir. Preferir archivos compactos y ambas maniobras.
        pool = [
            r
            for r in rows
            if r["arm"] == "base64"
            and r["case"] == k
            and r["width"] >= 144
            and r["glove"] == (j % 2 == 1)
            and r["condition"] == ("giro" if j in (1, 3) else "usual")
        ]
        if not pool:
            pool = [r for r in rows if r["arm"] == "base64" and r["case"] == k]

        def cost(r):
            return sum((src / (by[k, r["seed"], a]["key"] + ".mp4")).stat().st_size for a in ARMS)

        pool.sort(key=cost)
        seed = pool[0]["seed"] if k != "dobleTiempo" else picks[0]["seed"]
        r = by[k, seed, "base64"]
        cfg, h = plate(r["condition"], seed, "base64", False)
        _, mobile = plate(r["condition"], seed, "movil", False)
        idx = KINDS.index(k)
        law, goal, virtual = make_cases(seed)[idx]
        rec = dict(cfg, goal=goal, virtual=virtual, law61=law, limit61=0.105)
        if k == "dobleTiempo":
            rec["delay54"] *= 2.0
        frames = np.arange(-round(r["start"] * r["fps"]), 10 * r["fps"] + 1) / r["fps"]
        _, _, _, curve, _ = locked(h, h, rec, frames)
        from hashlib import sha256

        assert sha256(np.ascontiguousarray(curve).tobytes()).hexdigest() == r["curve"]
        videos = []
        for arm in ARMS:
            meta = by[k, seed, arm]
            s = score[meta["key"]]
            assert signature(src / (meta["key"] + ".mp4")) == s["sha"]
            videos.append(
                dict(
                    arm=arm,
                    mp4=encoded(name, meta["key"]),
                    seconds=float(s["seconds"]) if s["seconds"] else None,
                    fp=s["fp"] == "True",
                    hit=s["hit"] == "True",
                )
            )
        picks.append(
            dict(
                seed=seed,
                kind=k,
                law=law,
                glove=r["glove"],
                fps=r["fps"],
                width=r["width"],
                crf=r["crf"],
                goal=goal,
                start=r["start"],
                n=h.n,
                xy=((h.xy + [0.5, 0.5]) / [90, 160]).tolist(),
                tau=mobile.p65["tau"].tolist(),
                release=r["release"],
                curve=None if k == "nulo" else np.round(100 * (1 - curve[frames >= 0]), 3).tolist(),
                videos=videos,
            )
        )
    return picks


def contact_demo():
    report = json.loads((HERE / "Sombras.json").read_text())
    bank = json.loads((ROOT / "sombra65.json").read_text())
    frames = {}
    with (OUT / "Lecturas-sombra.csv").open(encoding="utf-8-sig") as fh:
        readings = {v["key"]: v for v in csv.DictReader(fh)}
    for label in ("bare", "glove", "failure"):
        if label == "failure":
            seed = 2101092
            scenes = [r for r in bank if r["seed"] == seed and r["case"] == "detenido"]
            assert all(r["start"] == r["onset"] == 5.2 for r in scenes)
            assert [v["arm"] for v in scenes if readings[v["key"]]["fp"] == "True"] == ["contacto"]
            assert round(float(readings[scenes[1]["key"]]["seconds"]), 2) == 2.88
        else:
            scenes = [r for r in bank if r["glove"] == (label == "glove") and r["marker"]]
            seed = min(r["seed"] for r in scenes)
        series = {}
        for r in scenes:
            if r["seed"] != seed:
                continue
            p = ROOT / "sombra65" / "clips" / (r["key"] + ".mp4")
            assert signature(p) == r["sha"]
            cap = cv.VideoCapture(str(p))
            fps = cap.get(cv.CAP_PROP_FPS)
            indices = [round((r["start"] + t) * fps) for t in (-0.60, 0.85)]
            pair = []
            for i in range(max(indices) + 1):
                ok, frame = cap.read()
                assert ok
                if i in indices:
                    ok, b = cv.imencode(".png", frame)
                    assert ok
                    pair.append(base64.b64encode(b.tobytes()).decode("ascii"))
            cap.release()
            assert len(pair) == 2
            series[r["arm"]] = pair
        assert set(series) == set(report["levels"])
        frames[label] = series
    return dict(report=report, frames=frames)


def main():
    result = json.loads((HERE / "Resultados.json").read_text())
    payload = json.dumps(
        dict(result=result, cases=selection("prueba65"), shadow=contact_demo()),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )
    target = OUT / "Laboratorio.html"
    target.write_text((HERE / "estudio.html").read_text().replace("/*DATOS*/", payload))
    print(target.name, target.stat().st_size)


if __name__ == "__main__":
    main()
