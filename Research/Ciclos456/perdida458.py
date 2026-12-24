"""Cuantificar si la red detecta el contraste que pierde el lector al comprimir."""

import json
import numpy as np
from scipy.stats import spearmanr
from datos458 import HERE, WORK, deviation


def main(rows):
    matrices = {}
    for tag in ("examen", "replica"):
        p = WORK / ("460" + tag)
        matrices.update(
            {
                r["key"]: x
                for r, x in zip(
                    json.loads(p.with_suffix(".json").read_text()),
                    np.load(p.with_suffix(".npy")),
                    strict=True,
                )
            }
        )
    lookup = {r["key"]: r for r in rows}
    rgb = {r["pair"]: matrices[r["key"]] for r in rows if r["crf"] == 0}
    assert len(rgb) == 144 and matrices.keys() == lookup.keys()
    out = {}
    for c in (18, 28, None):
        group = [r for r in rows if r["crf"] and (not c or r["crf"] == c)]
        pred = np.array([r["gpu"]["error"] for r in group])
        obs = np.array(
            [float(deviation(matrices[r["key"]], rgb[r["pair"]])) for r in group]
        )
        out[str(c or "ambos")] = dict(
            n=len(group),
            mean=float(obs.mean()),
            estimated=float(pred.mean()),
            mae=float(np.abs(obs - pred).mean()),
            spearman=float(spearmanr(obs, pred).statistic),
        )
    pairs = json.loads((HERE / "Colisiones460.json").read_text())["pairs"]
    assert len(pairs) == 144
    for c in (28, None):
        group = [r for r in pairs if not c or r["crf"] == c]
        y = np.array([p["firstFrame"] is None for p in group])
        loss = np.array(
            [
                np.mean([lookup[p[q]]["gpu"]["loss"] for q in ("key", "control")])
                for p in group
            ]
        )
        d = loss[y, None] - loss[~y][None, :]
        out["erasure" + str(c or "todos")] = dict(
            n=len(group),
            lost=int(y.sum()),
            auc=float(np.mean((d > 0) + 0.5 * (d == 0))),
            meanLost=float(loss[y].mean()),
            meanKept=float(loss[~y].mean()),
            detected=int((loss[y] > 0.10).sum()),
            flaggedOther=int((loss[~y] > 0.10).sum()),
        )
    (HERE / "Perdida458.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main(
        [json.loads(l) for l in (HERE / "Evaluacion460.jsonl").read_text().splitlines()]
    )
