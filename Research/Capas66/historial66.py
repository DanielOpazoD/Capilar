"""Revisión secundaria de los errores conocidos de 65 tras congelar los parámetros."""

import json

import cv2 as cv
import torch
from datos65 import ROOT as OLD
from leer65 import decode_bank, score

from capas66 import HERE, ROOT, decode, samples, save
from evaluar66 import manifest
from inferir66 import infer, load
from veto66 import evidence, intercept


def analyze(name, models, policy):
    a, b, *_ = decode_bank(name)
    rows = []
    for r, e in zip(a, b, strict=True):
        if name == "prueba65" and r["arm"] != "movil":
            continue
        hold = False
        risk = None
        if e is not None:
            path = OLD / name / "clips" / (r["key"] + ".mp4")
            c = cv.VideoCapture(str(path))
            fps = c.get(cv.CAP_PROP_FPS)
            count = int(c.get(cv.CAP_PROP_FRAME_COUNT))
            c.release()
            times = samples(fps, count)
            times = times[times / fps <= e["at"] + 1.0e-7]
            x = decode(path, times)
            m, q = [(v[0] + w[0]) * 0.5 for v, w in zip(*(infer(model, x[None]) for model in models))]
            s = evidence(m, q, times / fps, e)
            risk = s[policy["feature"]]
            hold = intercept(e, s, policy) is None
        result = score(r, e)
        rows.append(dict(seed=r["seed"], case=r["case"], arm=r["arm"], risk=risk, held=hold, **result))
    known = [r for r in rows if r["fp"]]
    return dict(
        videos=len(rows),
        valid=sum(r["valid"] for r in rows),
        hit=sum(r["hit"] for r in rows),
        lostValid=sum(r["valid"] and r["held"] for r in rows),
        lostHit=sum(r["hit"] and r["held"] for r in rows),
        known=known,
        fp=len(known),
        blocked=sum(r["held"] for r in known),
    )


def main():
    torch.set_num_threads(2)
    config = json.loads((HERE / "Politica.json").read_text())
    assert config["sources"] == manifest()
    models = [load(k) for k in (1, 2)]
    result = {}
    for k in ("sombra65", "prueba65"):
        part = analyze(k, models, config["policy"])
        print(k, {a: b for a, b in part.items() if a != "known"}, flush=True)
        result[k] = part
    assert result["prueba65"]["fp"] == 3 and result["sombra65"]["fp"] == 7
    save(ROOT / "Revision65.json", result)


if __name__ == "__main__":
    main()
