"""¿Qué separación queda realmente entre dos películas cuando se cruza el 90 %?
Solo auditoría con la geometría verdadera. No interviene en la selección de un reloj.
"""

from contacto546 import GROUPS, Z, HERE, data
import numpy as np
import json
from sensor534 import read


def compare(s):
    root = Z / "ondas"
    meta = json.loads((root / f"banco/meta/{s}.json").read_text())
    r = data(s)[3][0]
    if r["T"] > r["post"]:
        return []
    start = round(30 * meta[0]["start"])
    frame = round(30 * r["T"])
    last = round(30 * r["post"])
    with np.load(root / f"masks/{s}.npz") as f:
        mask = f["masks"]
        steps = f["steps"]

    def get(j):
        u = read(root / f"banco/clips/{meta[j]['key']}.mp4", start, start + last)[0]
        assert len(u) == last + 1
        return [v.astype("f") for v in u]

    pos = [get(j) for j in range(3)]
    neg = [get(j) for j in range(3, 6)]
    results = []
    for stage, n in [("cruce", frame), ("corte", last)]:
        core = mask[np.argmin(abs(steps - n))] == 0
        assert core.any() and core.shape == pos[0][n].shape[:2]
        for i, crf in enumerate([0, 18, 28]):
            a = pos[i][n][core]
            b = neg[i][n][core]
            difference = np.abs(a - b)
            coding = np.abs(a - pos[0][n][core])
            results.append(
                dict(
                    hand=s,
                    phase=stage,
                    crf=crf,
                    level=meta[0]["recovery"][n],
                    plateau=meta[3]["limit"],
                    mae=float(difference.mean()),
                    unchanged=float((difference == 0).all(1).mean()),
                    codingMAE=float(coding.mean()),
                    pixels=len(a),
                )
            )
    return results


if __name__ == "__main__":
    rows = []
    for s in GROUPS["ondas"]:
        rows += compare(s)
    agg = {}
    for stage in ["cruce", "corte"]:
        for q in [0, 18, 28]:
            tab = [r for r in rows if r["phase"] == stage and r["crf"] == q]
            h = len(tab)
            agg[f"{stage}{q}"] = dict(
                hands=h,
                identical=sum(r["mae"] == 0 for r in tab),
                **{
                    k: float(np.median([r[k] for r in tab]))
                    for k in ["mae", "unchanged", "codingMAE"]
                },
            )
    (HERE / "Contraste550.json").write_text(
        json.dumps(dict(aggregate=agg, rows=rows), indent=2) + "\n"
    )
    print(agg)
