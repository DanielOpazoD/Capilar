"""Prueba diagnóstica de normalización y ejemplos reproducidos. No selecciona el motor de decisión."""

import base64

import cv2 as cv
import numpy as np
import torch
from capas66 import save

from banco69 import HERE, ROOT
from banco_lectura69 import read
from confirmar69 import proposal
from cromatico69 import signals
from decision69 import decide
from lector_b69 import LectorB69
from reposo69 import GRID, decode


def study(name):
    index = read(ROOT / f"puntos/{name}/index.json")["rows"]
    meta = read(ROOT / f"{name}.json")
    obs = []
    for j in range(0, len(index), 6):
        if any(r["nuevo"] != "ok" for r in index[j : j + 2]):
            continue
        with np.load(ROOT / f"puntos/{name}/{meta[j]['seed']}.npz", allow_pickle=False) as f:
            value = signals({k: v[:2, 0] for k, v in f.items()})
        a = value[:, 1:4, 0].mean(1)
        g = value[:, -5:, 0].mean(1)
        # Misma amplitud temprana requerida en los tres brazos para evitar cambios de muestra.
        if min(a) <= 1.0:
            continue
        obs.append(np.stack((g, g / a, value[:, -5:, 3].mean(1)), 1))
    data = np.stack(obs)
    result = dict(available=len(meta) // 6, kept=len(obs))
    for k, n in enumerate(("direct", "relative", "reconstructed")):
        cross = data[:, 0, k]
        stop = data[:, 1, k]
        diff = stop[:, None] - cross[None, :]
        m = (diff > 0) + 0.5 * (diff == 0)
        result[n] = dict(
            paired=float(np.diag(m).mean()), unpaired=float(m[~np.eye(len(m), dtype=bool)].mean())
        )
    return result


def picture(img):
    ok, buf = cv.imencode(".png", img)
    assert ok
    return "data:image/png;base64," + base64.b64encode(buf).decode("ascii")


def example(reader, name, r, why):
    path = ROOT / name / "clips" / (r["key"] + ".mp4")
    t, x = decode(path)
    detail = reader.observar(t, x)
    if "seg" not in detail:
        return None
    s, p, v = detail["seg"], detail["points"], detail["vote"]
    seq = signals(detail["obs"])[0]
    early = p["origin"]
    orig = detail["obs"]["ref"][0, :13].mean(0)
    a = decide(v, reader.rule)[0]
    b = detail["event"]

    def seconds(e):
        return e["t90"] if e else None

    return dict(
        title=why,
        glove=r["glove"],
        pressure=r["pressure"],
        pre=r["pre"],
        start=s["start"],
        real=r["T"],
        old=seconds(a),
        new=seconds(b),
        reason=detail["reason"],
        ref=orig.tolist(),
        refFrame=picture(x[0]),
        origin=early.tolist(),
        frames=[picture(x[i]) for i in s["ids"][14:]],
        pos=p["xy"][14:].tolist(),
        t=GRID[14:].tolist(),
        g=seq[:, 0].tolist(),
        corrected=seq[:, 3].tolist(),
        noise=v["witness"]["noise"][0],
        green=v["witness"]["initial"][0],
    )


def examples():
    torch.set_num_threads(3)
    m = LectorB69()
    cases = {}
    for name in ("examen", "replica"):
        prior = {r["key"]: r["event"] for r in read(ROOT / (name + "-previo.json"))}
        for r, v in zip(
            read(ROOT / (name + ".json")), read(ROOT / (name + "-votos.json")), strict=True
        ):
            w = v["nuevo"]
            a = decide(w, m.rule)[0]
            b = proposal(w, m.rule)[0]
            if a and not r["T"] and not b:
                cases["detenido"] = (m, name, r, "Detención al 89,5 %")
            if (
                b
                and r["T"]
                and not prior[r["key"]]
                and abs(b["t90"] - r["T"]) < 0.5
                and r["pressure"] >= 5
            ):
                cases["acierto"] = (m, name, r, "Cruce recuperado")
            if w and not a and r["case"] == "lento" and r["T"] > 8.0 and r["glove"]:
                cases["lento"] = (m, name, r, "Relleno lento con guante")
    demo = [example(*cases[k]) for k in ("detenido", "acierto", "lento") if k in cases]
    assert all(demo)
    save(ROOT / "ejemplos.json", demo)
    print([(d["title"], d["real"], d["old"], d["new"]) for d in demo])


if __name__ == "__main__":
    report = {n: study(n) for n in ("examen", "replica")}
    save(HERE / "Normalizacion.json", report)
    print(report, flush=True)
    examples()
