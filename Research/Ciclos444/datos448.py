"""Regenerar ejemplos de simulación 400, 418, 424 y 430 sin las respuestas del piloto."""

import csv
import json
from pathlib import Path
from hashlib import sha256

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos444"
BANKS = (400, 418, 424, 430)


def export():
    src = HERE.parent / "Ciclos438"
    base = WORK.parent / "ciclos438/nube/banco438.npz"
    assert (
        sha256(base.read_bytes()).hexdigest()
        == json.loads((src / "nube/matrices.json").read_text())["input"]
    )
    data = {}
    hands = set()
    curves = {"entrena": [], "verifica": []}
    for i, n in enumerate(BANKS):
        p = HERE.parent / f"Ciclos{n - 4}"
        refs = json.loads((p / f"Curvas{n}.json").read_text())
        with (p / f"Evaluacion{n}.csv").open() as f:
            rows = list(csv.DictReader(f))
        seeds = sorted({int(r["seed"]) for r in rows})
        assert len(seeds) == 48 and not hands.intersection(seeds)
        hands.update(seeds)
        for r in rows:
            group = (
                "verifica" if seeds.index(int(r["seed"])) // 4 in (2, 9) else "entrena"
            )
            residual = np.array(refs[r["key"]]["target"])
            assert residual.shape == (38,) and (residual.max() == 0) == (
                r["case"] == "nula"
            )
            # Sin blanqueamiento, ningún porcentaje de recuperación está definido.
            recovery = 1 - residual if r["case"] != "nula" else residual
            curves[group].append(
                [
                    i,
                    float(r["T"] or 0),
                    int(r["case"] == "detenida"),
                    int(r["valid"]),
                    *recovery,
                ]
            )
    with np.load(base, allow_pickle=False) as f:
        for k, arr in curves.items():
            ys = np.array(arr, dtype="f")
            assert np.array_equal(ys[:, :4], f[k + "_label"][:, :4])
            data[k + "_x"] = np.ascontiguousarray(f[k + "_x"][:, :, :124])
            data[k + "_label"] = np.column_stack([f[k + "_label"], ys[:, 4:]])
    dest = WORK / "nube/banco448.npz"
    np.savez_compressed(dest, **data)
    info = dict(
        input=sha256(dest.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        n=len(curves["entrena"]),
        v=len(curves["verifica"]),
        banks=BANKS,
        hands=len(hands),
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    export()
