"""¿Qué se sacrificaría al exigir la puntuación nueva también a las cifras heredadas?"""

import json
from pathlib import Path
from pares import score

HERE = Path(__file__).resolve().parent


def summarize(data, cut):
    inherited = [r for r in data if r["base"]]
    below = [r for r in inherited if r["confidence"] is None or r["confidence"] <= cut]

    def count(rows):
        m = [score(r, r["base"]) for r in rows]
        return dict(
            n=len(m),
            hit=sum(a["hit"] for a in m),
            false=sum(a["fp"] for a in m),
            slowHit=sum(a["hit"] and r["T"] >= 6 for r, a in zip(rows, m)),
        )

    return dict(previous=count(inherited), wouldReject=count(below))


if __name__ == "__main__":

    def read(name):
        return json.loads((HERE.parent / (name + ".json")).read_text())

    cut = read("Politica")["cut"]
    results = {k: summarize(read(k), cut) for k in ("Lecturas", "Reto")}
    print(results)
    (HERE / "Veto.json").write_text(json.dumps(results, indent=1) + "\n")
