"""Evaluación posterior con plazos concordantes. No modifica la decisión oficial."""

from concurrent.futures import ProcessPoolExecutor
import torch
from preparar239 import standard, inputs
from lector238 import batch, analyze, FIXED
from sello238 import verify
from rutas234 import ROOT, T, write
from consenso234 import consensus, cases

COLS = ("220", "232", "238", *FIXED)


def direct(pair):
    row, path = pair
    result = analyze(path)
    trial = {k: result.get(k) for k in COLS}
    trial["consenso"] = consensus(trial)
    diffs = []
    for key in trial:
        assert bool(row[key]) == bool(trial[key]), (row["key"], key)
        if row[key]:
            diffs.append(abs(row[key]["t90"] - trial[key]["t90"]))
    error = max(diffs, default=0.0)
    assert error < 0.001
    return error


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    results = {}
    for k in ("173", "estres"):
        meta, keys, rows, x, g, start = standard(k, T, True)
        pred = batch(dict(**inputs(rows), x=x, geom=g, start=start))
        results.update(
            {
                key: {n: r[n] for n in ("220", "232")} | new
                for key, r, new in zip(keys, rows, pred, strict=True)
            }
        )
        print(k, len(meta), len(keys), flush=True)
    output = []
    sample = []
    for i, (r, p) in enumerate(cases()):
        out = {k: r[k] for k in ("key", "seed", "start", "T", "sha")}
        out.update({k: results.get(r["key"], {}).get(k) for k in COLS})
        out["consenso"] = consensus(out)
        if i % 72 == 0 or any(
            bool(out[k]) != bool(out["consenso"]) for k in ("232", "238")
        ):
            sample.append((out, p))
        output.append(out)
    assert len(output) == 576 and results.keys() <= {r["key"] for r in output}
    with ProcessPoolExecutor(4) as pool:
        for (r, _), error in zip(sample, pool.map(direct, sample), strict=True):
            r["delta"] = error
    verify()
    write(ROOT / "Extra.json", output)
    print("Relecturas", len(sample))
