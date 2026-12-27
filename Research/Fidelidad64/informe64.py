"""Informe autónomo. Solo contiene vídeos generados. El recuadro del caso es opcional y local."""

import base64
import csv
import json
import sys

import numpy as np

from bandas64 import HERE, OUT, ROOT
from pliegues64 import arms
from reunir64 import SETS, load


def demos(name, arm, task, seed=None):
    with (ROOT / f"{name}-lecturas.csv").open() as f:
        rows = list(csv.DictReader(f))
    if seed is None:
        seed = next(
            int(x["seed"])
            for x in rows
            if x["case"] == task and x["arm"] == arm and x["condition"] == "usual"
        )
    items = [x for x in rows if x["case"] == task and int(x["seed"]) == seed]
    assert tuple(x["arm"] for x in items) == arms(name)
    assert len({x["curve"] for x in items}) == 1
    clips = []
    for x in items:
        src = ROOT / name / "clips" / (x["key"] + ".mp4")
        media = base64.b64encode(src.read_bytes()).decode("ascii")
        clips.append(dict(arm=x["arm"], src=media, t=float(x["seconds"]) if x["seconds"] else None))
    return dict(
        seed=seed,
        start=float(items[0]["start"]),
        fps=int(items[0]["fps"]),
        goal=float(items[0]["T"]) if items[0]["T"] else None,
        clips=clips,
    )


def build(private=False, pilot=False):
    names = SETS[:1] if pilot else SETS
    if pilot:
        data = {
            n: {k: load(n + "-" + k) for k in ["bandas", "motor", "origen", "rastreo"]}
            for n in names
        }
    else:
        data = json.loads((OUT / "Resultados.json").read_text())
    cases = [
        demos("ensayo64", "liso", "detenido", 2001072),
        demos("ensayo64", "original", "rapido", 2001040),
    ]
    if not pilot:
        cases.append(demos("trama64", "textura", "lento", 2002004))
    case = None
    if private:
        from contraste64 import DIST, IDX, REF

        t = np.genfromtxt(ROOT / "privado270.csv", delimiter=",")[:, 0]
        s = np.genfromtxt(ROOT / "contraste270.csv", delimiter=",")
        case = dict(
            t=t.tolist(),
            line=[None if not np.isfinite(v) else float(v) for v in s[:, 0]],
            guided=[None if not np.isfinite(v) else float(v) for v in s[:, 1]],
            marks=[[j, v] for j, v in zip(IDX, DIST.tolist()) if j != REF],
            anchor=REF,
            check=load("contraste")["270"],
        )
    raw = json.dumps(
        dict(data=data, cases=cases, private=case), separators=(",", ":"), allow_nan=False
    )
    html = (HERE / "informe.html").read_text().replace("/*__PAYLOAD__*/", raw)
    path = (ROOT / "prueba.html") if pilot else OUT / "Informe.html"
    path.write_text(html)
    print(path.name, len(html))


if __name__ == "__main__":
    build("--local" in sys.argv, "--demo" in sys.argv)
