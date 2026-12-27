"""Diagnóstico exploratorio por pares. Las referencias se usan solo para alinear la evaluación."""

import json

import numpy as np
from metricas287 import read
from reloj279 import AXIS
from rutas282 import BUILD

from espacio288 import chunks, corrected
from persistencia290 import evidence
from sello292 import ROOT, verify


def comparison(name):
    src = BUILD / "ciclos288/lectura" / name
    raw = np.load(src / "raw/Aestres.npy", mmap_mode="r")
    # Todas las señales se calculan antes de abrir las parejas.
    ev = evidence(raw)
    signals = {}
    for ref in ("falange", "halo"):
        signals[ref] = ev[ref]
        signals["rg_" + ref] = np.concatenate(
            [corrected(m, ref)[2][:, :, :4].mean(2) for m in chunks(raw)]
        )
    with np.load(src / "entradas/Aestres.npz") as f:
        onset = f["start"]
    rows = read(src / "entradas/Aestres.json")
    table = {(r["seed"], r["slot"]): r for r in rows}
    results = []
    for r in rows:
        if r["T"] is None:
            continue
        s = table[r["seed"], r["slot"] + 1]
        assert s["T"] is None and s["start"] == r["start"]
        i, j = r["index"], s["index"]
        if i is None or j is None:
            continue
        record = {
            "base": r["contrast"] == 1,
            "seed": r["seed"],
            "motion": r["slot"] >= 4,
        }
        for key, t in [("cruce", r["T"]), ("mas1", r["T"] + 1), ("final", 9.5)]:
            values = {}
            for field, curve in signals.items():
                offsets = [r["start"] + t - onset[idx] for idx in (i, j)]
                before, after = [
                    np.interp(rel, AXIS, curve[idx], left=np.nan, right=np.nan)
                    for rel, idx in zip(offsets, (i, j), strict=True)
                ]
                values[field] = after - before
            record[key] = values
        results.append(record)
    return results


def summarize(rows):
    result = {}
    for k in ("cruce", "mas1", "final"):
        stats = {}
        for field in ("falange", "halo", "rg_falange", "rg_halo"):
            delta = np.array([r[k][field] for r in rows])
            valid = delta[np.isfinite(delta)]
            stats[field] = {
                "pairs": len(valid),
                "ordered": int((valid > 0).sum()),
                "tied": int((valid == 0).sum()),
                "rank": float(((valid > 0) + 0.5 * (valid == 0)).mean()),
                "median": float(np.median(valid)),
            }
        result[k] = stats
    return result


if __name__ == "__main__":
    verify()
    out = {}
    all_pairs = []
    for k in ("examen", "confirmacion"):
        pairs = comparison(k)
        out[k] = summarize(pairs)
        all_pairs.extend(pairs)
    for field in ("base", "motion"):
        for flag in (True, False):
            out[field + str(flag)] = summarize(
                [r for r in all_pairs if r[field] == flag]
            )
    print(len(all_pairs), "parejas")
    (ROOT / "Separacion293.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
