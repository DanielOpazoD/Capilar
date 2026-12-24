"""Contraste posterior al cierre. Nunca emparejar celdas ópticas con zonas simuladas."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from auditar520 import TAGS, compare, first_crossing
from banco520 import CASES, CRFS

HERE = Path(__file__).resolve().parent


def references(data, records):
    """Una referencia por mano y condición. El cuadro 301 significa censura."""
    compare(data, records)
    out = {}
    w = data["weights"]
    for case in ("llega", "detenida"):
        y = data[case]
        global_frame = first_crossing(np.einsum("ntz,nz->nt", y, w).round(10))
        local = first_crossing(y)
        med = np.median(local, axis=1)
        weighted = first_crossing(
            ((y >= 0.9 - 1e-10) * w[:, None, :]).sum(axis=-1), 0.5
        )

        def clock(k):
            return float(k / 30) if k <= 300 else None

        for i, ref in enumerate(records):
            if ref["tag"] not in TAGS:
                continue
            seed = ref["seed"]
            out[seed, case] = {
                "tag": ref["tag"],
                "group": ref["group"],
                "truth": clock(global_frame[i]),
                "median13": clock(med[i]),
                "weighted13": clock(weighted[i]),
                "censored13": int((local[i] > 300).sum()),
            }
            out[seed, "nula"] = {
                "tag": ref["tag"],
                "group": ref["group"],
                "truth": None,
                "median13": None,
                "weighted13": None,
                "censored13": None,
            }
    return out


def optical(z):
    """La falta de ajuste no identifica un tiempo censurado a la derecha."""
    valid = np.array([v is not None for v in z["times"]])
    w = np.asarray(z["weights"], dtype=float)
    n = int(valid.sum())
    assert w.shape == valid.shape == (25,) and z["n"] == n
    assert np.all(w >= 0) and np.array_equal(w > 0, valid)
    assert z["time"] is None or (0 < z["time"] <= 9.5)
    assert not z["confirmed"] or z["time"] is not None
    m = wm = None
    after = full = 0
    if n:
        vals = np.asarray(z["times"], dtype=float)[valid]
        assert np.all(np.isfinite(vals) & (vals > 0))
        assert np.isclose(w.sum(), 1)
        order = vals.argsort()
        m = float(np.median(vals))
        wm = float(vals[order[np.searchsorted(np.cumsum(w[valid][order]), 0.5)]])
        after = int((vals > 9.5).sum())
        full = int((vals > 10).sum())
    else:
        assert z["time"] is None
    return {
        "clock": z["time"],
        "confirmed": z["time"] if z["confirmed"] else None,
        "median25": m,
        "weighted25": wm,
        "fitted25": n,
        "extrapolated95": after,
        "extrapolated10": full,
    }


def errors(rows, estimate, target):
    used = [r for r in rows if r[estimate] is not None and r[target] is not None]
    err = np.array([r[estimate] - r[target] for r in used])
    return {
        "n": len(used),
        "hands": len({r["seed"] for r in used}),
        "mae": float(np.mean(abs(err))) if len(used) else None,
        "bias": float(np.mean(err)) if len(used) else None,
        "hits": int(np.sum(abs(err) < 0.5)),
    }


def summarize(rows):
    assert rows and len({r["case"] for r in rows}) == 1
    case = rows[0]["case"]
    hands = {r["seed"]: r for r in rows}
    summary = {
        "hands": len(hands),
        "files": len(rows),
        "modelClock": sum(r["clock"] is not None for r in rows),
        "modelConfirmed": sum(r["confirmed"] is not None for r in rows),
        "noFit": sum(not r["fitted25"] for r in rows),
        "fitWithoutClock": sum(r["fitted25"] > 0 and r["clock"] is None for r in rows),
        "fittedCells": sum(r["fitted25"] for r in rows),
        "excludedCells": sum(25 - r["fitted25"] for r in rows),
        "beyond95": sum(r["extrapolated95"] for r in rows),
        "beyond10": sum(r["extrapolated10"] for r in rows),
        "clockVsMedian25": errors(rows, "clock", "median25"),
        "clockVsWeighted25": errors(rows, "clock", "weighted25"),
    }
    if case != "nula":
        unique = list(hands.values())
        summary.update(
            censoredCells13=sum(r["censored13"] for r in unique),
            censoredMedian13=sum(r["median13"] is None for r in unique),
            censoredWeighted13=sum(r["weighted13"] is None for r in unique),
            median25VsMedian13=errors(rows, "median25", "median13"),
            weighted25VsWeighted13=errors(rows, "weighted25", "weighted13"),
        )
        if case == "llega":
            same = [
                r for r in rows if r["clock"] is not None and r["median13"] is not None
            ]
            summary.update(
                vsGlobal={
                    k: errors(unique if k.endswith("13") else rows, k, "truth")
                    for k in (
                        "clock",
                        "confirmed",
                        "median13",
                        "weighted13",
                        "median25",
                        "weighted25",
                    )
                },
                pairedVsGlobal={
                    k: errors(same, k, "truth")
                    for k in ("clock", "median13", "median25")
                },
                clockVsMedian13=errors(rows, "clock", "median13"),
                clockVsWeighted13=errors(rows, "clock", "weighted13"),
            )
    return summary


def analyze(rows, refs):
    matched = []
    assert len(rows) == len({r["key"] for r in rows}) == len(refs) * len(CRFS)
    assert {(r["seed"], r["case"], r["crf"]) for r in rows} == {
        (s, c, k) for s, c in refs for k in CRFS
    }
    for r in rows:
        ref = refs[r["seed"], r["case"]]
        assert ref["tag"] == r["tag"] and ref["truth"] == r["T"]
        matched.append(
            dict(
                seed=r["seed"],
                case=r["case"],
                crf=r["crf"],
                **ref,
                **optical(r["zones"]),
            )
        )
    result = {}
    for case in CASES:
        selected = [r for r in matched if r["case"] == case]
        result[case] = {
            "all": summarize(selected),
            "byCrf": {
                str(k): summarize([r for r in selected if r["crf"] == k]) for k in CRFS
            },
            "byGlobalBand": {
                g: summarize([r for r in selected if r["group"] == g])
                for g in sorted({r["group"] for r in selected})
            }
            if case == "llega"
            else {},
        }
    return result


def main():
    if not __debug__:
        raise RuntimeError("La auditoría necesita aserciones activas")
    files = [
        HERE / f for f in ("Evaluacion520.jsonl", "Auditoria520.json", "Zonas520.npz")
    ]
    rows = [json.loads(line) for line in files[0].read_text().splitlines()]
    audit = json.loads(files[1].read_text())
    with np.load(files[2], allow_pickle=False) as archive:
        refs = references(dict(archive), audit["references"])
    assert len(refs) == 48 * 3
    report = dict(
        sha256={p.name: sha256(p.read_bytes()).hexdigest() for p in files},
        notes=[
            "Solo diagnóstico del reloj de zonas. Una hipótesis condicional carece por sí sola de valor de decisión.",
            "Cada diferencia resta la segunda magnitud de la primera. Tiempos en segundos y aciertos con error absoluto menor de 0,5 s.",
            "Las zonas simuladas se cuentan una vez por mano. Las mediciones ópticas y las comparaciones pareadas se cuentan por codificación.",
            "La mediana de 13 conserva los cruces posteriores a 10 s como censura. La óptica usa solo celdas con ajuste, incluidas extrapolaciones más allá de 9,5 s.",
            "Las mallas difieren espacialmente. Solo se comparan resúmenes y los controles carecen de T90 global.",
        ],
        **analyze(rows, refs),
    )
    (HERE / "Huella520.json").write_text(
        json.dumps(report, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(report["llega"]["all"])


if __name__ == "__main__":
    main()
