"""Diagnóstico posterior. Descomponer cuánto cambia la red entre dos escenas de la misma mano."""

import csv
import json
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "Intercambios305.csv"
PARTS = ("referencias", "zonas", "gradientes")
MEASURES = ("prob", "date", "tail")


def contributions(matrix):
    # Las 6 permutaciones dan exactamente la media de las aportaciones marginales.
    assert matrix.shape[1] == 8
    output = np.zeros((len(matrix), 3, matrix.shape[2]))
    for order in permutations(range(3)):
        old = 0
        for part in order:
            new = old | (1 << part)
            output[:, part] += (matrix[:, new] - matrix[:, old]) / 6
            old = new
    np.testing.assert_allclose(output.sum(1), matrix[:, 7] - matrix[:, 0], atol=1e-8)
    return output


def extract(bank):
    import torch

    from archivo305 import DEST, inputs_for
    from sello304 import verify
    from senales301 import signals

    verify()
    torch.set_num_threads(1)
    a, _, source = inputs_for(bank)
    x = a["profile"]
    by = {
        row["key"]: row["index"]
        for row in json.loads(source.with_suffix(".json").read_text())
    }
    rows = json.loads((DEST / (bank + ".json")).read_text())
    index = {(row["seed"], row["slot"]): row for row in rows}
    assert len(index) == len(rows)
    pairs = []
    for r in rows:
        if r["slot"] not in (2, 3, 4, 5):
            continue
        s = index[r["seed"], r["slot"] % 2]
        assert s["T"] == r["T"] and s["arm"] == "limpio"
        if s.get("prob") is not None and r.get("prob") is not None:
            pairs.append((s, r))
    assert len(rows) == 768
    results = []
    for start in range(0, len(pairs), 12):
        subset = pairs[start : start + 12]
        combos = []
        for old, new in subset:
            left, right = x[by[old["key"]]], x[by[new["key"]]]
            for mask in range(8):
                combos.append(
                    np.concatenate(
                        [
                            (right if mask & (1 << i) else left)[:, p:q]
                            for i, (p, q) in enumerate([(0, 14), (14, 66), (66, 92)])
                        ],
                        1,
                    )
                )
        v = signals(np.stack(combos))
        m = np.column_stack([v[k] for k in MEASURES]).reshape(len(subset), 8, -1)
        parts = contributions(m)
        for i, (s, r) in enumerate(subset):
            record = {
                k: r[k]
                for k in ("key", "seed", "arm", "T", "slot", "contrast", "ceiling")
            }
            record.update(serie=bank, fp=int(bool(r["304"]) and r["T"] is None))
            for j, k in enumerate(MEASURES):
                np.testing.assert_allclose(m[i, [0, 7], j], [s[k], r[k]], atol=5e-5)
                for q in range(8):
                    record[f"{k}_{q}"] = m[i, q, j]
                for t, name in enumerate(PARTS):
                    record[f"{k}_{name}"] = parts[i, t, j]
            results.append(record)
    verify()
    path = DEST / (bank + "-cambios.csv")
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    print(bank, len(results))


def export():
    from archivo305 import DEST

    files = [
        (DEST / (bank + "-cambios.csv")).read_text().splitlines()
        for bank in ("examen", "confirmacion")
    ]
    assert files[0][0] == files[1][0]
    FILE.write_text("\n".join(files[0] + files[1][1:]) + "\n")


def summary():
    with FILE.open() as f:
        rows = list(csv.DictReader(f))
    assert len({r["key"] for r in rows}) == len(rows)
    v = np.array(
        [
            [[float(r[k + "_" + str(q)]) for k in MEASURES] for q in range(8)]
            for r in rows
        ]
    )
    result = {}
    terms = contributions(v)
    for name in ("luz", "movimiento"):
        for negative in [False, True]:
            ids = [
                i
                for i, r in enumerate(rows)
                if r["arm"] == name and (not r["T"]) == negative
            ]
            j = 0 if negative else 1
            effect = v[ids, 7, j] - v[ids, 0, j]
            block = {
                "pairs": len(ids),
                "missing": 192 - len(ids),
                "mean": float(np.mean(effect)),
                "medianAbs": float(np.median(abs(effect))),
                "meanAbs": float(np.mean(abs(effect))),
                "meanAbsByPart": dict(
                    zip(PARTS, np.mean(abs(terms[ids, :, j]), 0).tolist())
                ),
            }
            if negative:
                block["above95"] = [int((v[ids, q, j] > 0.95).sum()) for q in (0, 7)]
                block["newAbove95"] = int(
                    ((v[ids, 7, j] > 0.95) & (v[ids, 0, j] <= 0.95)).sum()
                )
            else:
                truth = np.array([float(rows[i]["T"]) for i in ids])
                block["mae"] = [
                    float(np.mean(abs(v[ids, q, j] - truth))) for q in (0, 7)
                ]
            result[name + ("Control" if negative else "Recuperacion")] = block
    result["examples"] = [
        {
            "key": r["key"],
            "arm": r["arm"],
            "seed": r["seed"],
            "limit": float(r["ceiling"]),
            "from": v[i, 0, 0],
            "to": v[i, 7, 0],
            "contributions": dict(zip(PARTS, terms[i, :, 0].tolist())),
        }
        for i, r in enumerate(rows)
        if int(r["fp"])
    ]
    (ROOT / "Atribucion305.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
    print(result)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if sys.argv[1:] and sys.argv[1] in ("examen", "confirmacion"):
        extract(sys.argv[1])
    else:
        if "--exportar" in sys.argv:
            export()
        summary()
