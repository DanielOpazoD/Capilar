"""Análisis adicional sin emisión. Recalibrar la última probabilidad o conservar el historial."""

import json
import sys
from hashlib import sha256
from collections import defaultdict
import numpy as np
from rutas496 import HERE, WORK
from lector496 import verify, SEAL
from evaluar496 import ARCHIVE
from incertidumbre495 import load
from metricas496 import TAGS, band, auc

WEIGHTS = HERE / "Actualizacion496.json"
MODES = ("ultima", "historial")


def matrix(rows, j, mode):
    # Las cuatro salidas estiman un mismo evento desde distintos plazos.
    p = np.clip(np.asarray([r["dual"]["at8"][: j + 1] for r in rows]), 1e-4, 1 - 1e-4)
    logit = np.log(p / (1 - p))
    if mode == "ultima":
        features = logit[:, [-1]]
    elif mode == "historial":
        features = np.column_stack((logit[:, 0], np.diff(logit, axis=1)))
    else:
        raise ValueError(mode)
    return np.column_stack((np.ones(len(rows)), features))


def target(rows):
    return np.array([float(bool(r["T"] and r["T"] <= 8 + 1e-7)) for r in rows])


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def fit(x, y):
    # Tres codificaciones por episodio. La penalización se fija para todos los plazos.
    coef = np.zeros(x.shape[1])
    reg = np.eye(x.shape[1]) * 1.5
    reg[0, 0] = 0.01
    for _ in range(40):
        p = sigmoid(x @ coef)
        step = np.linalg.solve(
            x.T @ (x * (p * (1 - p))[:, None]) / 3 + reg, x.T @ (p - y) / 3 + reg @ coef
        )
        coef -= step
        if np.max(abs(step)) < 1e-9:
            break
    return coef.tolist()


def signatures():
    return [
        sha256(p.read_bytes()).hexdigest() for p in (SEAL, HERE / "actualizar496.py")
    ]


def calibrate():
    prev = json.loads((WORK / "historico.json").read_text())
    seeds = sorted(set(load()["fit"] + load()["calibrate"]))
    if len(prev) != 1008 or sorted({r["seed"] for r in prev}) != seeds:
        raise ValueError("Se admite solo el conjunto histórico 490")
    rows = [r for r in prev if r["valid"]]
    weights = {
        mode: [fit(matrix(rows, j, mode), target(rows)) for j in range(4)]
        for mode in MODES
    }
    assert weights["ultima"][0] == weights["historial"][0]
    with WEIGHTS.open("x") as f:
        json.dump(
            dict(proof=signatures(), hands=seeds, n=len(rows), weights=weights),
            f,
            indent=2,
        )
        f.write("\n")


def predictions(rows, weights):
    return {
        k: np.column_stack(
            [sigmoid(matrix(rows, j, k) @ beta) for j, beta in enumerate(series)]
        )
        for k, series in weights.items()
    }


def audit(rows):
    cfg = json.loads(WEIGHTS.read_text())
    assert cfg["proof"] == signatures() and not set(cfg["hands"]) & {
        r["seed"] for r in rows
    }
    rr = [r for r in rows if r["valid"]]
    preds = predictions(rr, cfg["weights"])
    assert np.array_equal(preds["historial"][:, 0], preds["ultima"][:, 0])
    preds["directa"] = np.array([r["dual"]["at8"] for r in rr])
    y = target(rr)
    result = {}
    for tag in ("total", *TAGS):
        parts = {}
        for key, pop in (
            ("todo", lambda r: True),
            ("activas", lambda r: bool(r["T"])),
            ("banda", band),
        ):
            idx = [
                i
                for i, r in enumerate(rr)
                if pop(r) and (tag == "total" or r["tag"] == tag)
            ]
            part = {
                method: [auc(y[idx], matrix[idx, j]) for j in range(4)]
                for method, matrix in preds.items()
            }
            if tag == "total":
                group = defaultdict(list)
                for i in idx:
                    row = rr[i]
                    values = [
                        (preds[m][i, j] - y[i]) ** 2
                        for m, j in (
                            ("historial", 3),
                            ("ultima", 3),
                            ("ultima", 0),
                            ("directa", 3),
                        )
                    ]
                    group[(row["tag"], row["seed"])].append(
                        [*(values[0] - v for v in values[1:]), 1]
                    )
                rng = np.random.default_rng(496)
                count = 0
                for label in TAGS:
                    mat = np.array(
                        [np.sum(v, axis=0) for (t, _), v in group.items() if t == label]
                    )
                    count += mat[rng.integers(len(mat), size=(10000, len(mat)))].sum(1)
                delta = count[:, :3] / count[:, 3:]
                part["intervals"] = dict(
                    zip(
                        ("vsUltima", "vsInicial", "vsDirecta"),
                        np.percentile(delta, [2.5, 97.5], axis=0).T.tolist(),
                        strict=True,
                    )
                )
            parts[key] = part
        result[tag] = parts
    return result


if __name__ == "__main__":
    verify(archive=True)
    if "--calibrar" in sys.argv:
        calibrate()
    else:
        data = audit([json.loads(line) for line in ARCHIVE.read_text().splitlines()])
        (HERE / "Evolucion496.json").write_text(
            json.dumps(data, indent=2, allow_nan=False) + "\n"
        )
        for k, x in data["total"].items():
            print(
                k,
                {m: [round(v["brier"], 4) for v in x[m]] for m in (*MODES, "directa")},
                x["intervals"],
            )
