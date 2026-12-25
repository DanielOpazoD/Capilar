"""Repetir la prueba de la referencia, separando el archivo del panel nuevo."""

import csv
import json
from pathlib import Path

import numpy as np

from evaluar556 import avg, bootstrap, digest, n

HERE = Path(__file__).resolve().parent
PANELS = {"archivo": 96, "anteriores": 152, "nuevas": 64}
KEYS = {"544": "old", "556": "original", "556R": "robust"}


def stats(d):
    v = (d["y"] > 0) & (d["y"] <= d["end"] + d["delta"] + 1e-5)
    old = np.isfinite(d["old"])
    expected = np.where(old | d["stable"], d["original"], np.nan)
    np.testing.assert_array_equal(expected, d["robust"])
    np.testing.assert_array_equal(d["old"][old], d["original"][old])
    control = d["control"]
    a = dict(
        manos=len(np.unique(d["seed"])),
        controles=n(control),
        visibles=n(v),
        pendientes=n(~v & ~control),
        incidencias=[],
    )
    first = None
    for label, k in KEYS.items():
        p = d[k]
        give = np.isfinite(p)
        geom = np.where(old, d["core"], d["anatomy"])
        right = v & geom & (abs(p - d["y"]) < 0.5)
        risk = give & (~v | ~geom)
        if first is None:
            first = right
        diff = right.astype(int) - first
        a[label] = dict(
            cifras=n(give),
            aciertos=n(right),
            cobertura=avg(right[v]),
            mae=avg(abs(p - d["y"])[give & v]),
            fp=n(give & control),
            fpNuevos=n(give & control & ~old),
            riesgosNuevos=n(risk & ~old),
            antes=n(give & ~control & ~v),
            tejido=n(give & ~geom),
            fueraTolerancia=n(give & v & ~right),
            manosAcertadas=len(np.unique(d["seed"][right])),
            manosNuevas=len(np.unique(d["seed"][right & ~old])),
            ic95Cambio=bootstrap({"visible": v}, diff),
        )
    for i in np.flatnonzero(
        np.isfinite(d["original"]) & (~v | ~np.where(old, d["core"], d["anatomy"]))
    ):
        a["incidencias"].append(
            dict(
                mano=int(d["seed"][i]),
                crf=int(d["crf"][i]),
                caso=str(d["case"][i]),
                iluminacion=str(d["light"][i]),
                limite=float(d["Tlimit"][i]),
                original=float(d["original"][i]),
                previo=bool(old[i]),
                persiste=bool(np.isfinite(d["robust"][i])),
                superaAmbas=bool(d["stable"][i]),
                indice=float(d["score"][i]),
                sinCorreccion=float(d["rawScore"][i]),
            )
        )
    return a, v


def run():
    result = {}
    history = []
    hands = set()
    for name, h in json.loads((HERE / "SelloR556.json").read_text()).items():
        assert h == digest(HERE / name)
    with (HERE / "Replica556.csv").open("w", newline="") as file:
        csvout = csv.writer(file)
        csvout.writerow(
            [
                "panel",
                "mano",
                "crf",
                "caso",
                "luz",
                "T90",
                "visible",
                "base544",
                "estimacion556",
                "estimacion556R",
                "confianza",
                "confianzaSinCorreccion",
                "superaAmbas",
            ]
        )

        def sec(t):
            return round(float(t), 6) if np.isfinite(t) else ""

        for name, count in PANELS.items():
            path = HERE / f"Replica-{name}.npz"
            with np.load(path, allow_pickle=False) as f:
                d = {k: f[k] for k in f.files}
            ids = set(d["seed"])
            assert not ids & hands and len(ids) == count and len(d["seed"]) == 9 * count
            history.append(d)
            hands.update(ids)
            x, v = stats(d)
            x["sha256"] = digest(path)
            result[name] = x
            for i, s in enumerate(d["seed"]):
                csvout.writerow(
                    [
                        name,
                        s,
                        d["crf"][i],
                        d["case"][i],
                        d["light"][i],
                        sec(d["y"][i]) if v[i] or d["y"][i] > 0 else "",
                        v[i],
                        *[
                            sec(d[k][i])
                            for k in ["old", "original", "robust", "score", "rawScore"]
                        ],
                        d["stable"][i],
                    ]
                )
    result["conjunto"], _ = stats(
        {k: np.concatenate([v[k] for v in history]) for k in history[0]}
    )
    (HERE / "Replica556.json").write_text(
        json.dumps(result, allow_nan=False, indent=2, ensure_ascii=False) + "\n"
    )
    return result


if __name__ == "__main__":
    for name, d in run().items():
        print(
            name,
            d["visibles"],
            d["controles"],
            [(k, d[k]["aciertos"], d[k]["fp"], d[k]["mae"]) for k in KEYS],
        )
