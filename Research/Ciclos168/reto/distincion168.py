"""Auditar la primera diferencia entre parejas sintéticas sin consultar predicciones."""

import argparse
import json
from pathlib import Path
import time

import numpy as np


HERE = Path(__file__).resolve().parent
BANK = HERE.parents[2] / "build/ciclos168/estres"
ARM = ("limpio", "luz", "movimiento", "ambos")
CENTERS = 0.50 + 0.25 * np.arange(38)


def sample(r):
    with np.load(BANK / "raw" / (r["key"] + ".npz"), allow_pickle=False) as f:
        assert f["digest"].item() == r["sha"]
        if float(f["start"]) < 0:
            return None, None
        x = f["x"].astype(float)
        assert x.shape == (39, 150, 4)
        return float(f["start"]), x[1:, :13, :3]


def paired(p, q, audit):
    assert p["seed"] == q["seed"] == audit["seed"]
    assert p["paired82"] == q["key"] and q["paired82"] == p["key"]
    assert p["start"] == q["start"] and p["arm90"] == q["arm90"]
    assert 6 <= p["T"] < 8 and q["T"] is None
    assert p["fps"] == q["fps"] == 30
    k = audit["firstDifference"]["perfusion"][ARM.index(p["arm90"])]
    end = round(30 * p["start"]) + 301
    assert audit["protectedFrames"]["perfusion"] <= k <= end
    target = p["start"] + p["T"]
    frame = k / 30 if k < end else np.inf
    a, x = sample(p)
    b, y = sample(q)
    output = dict(
        seed=p["seed"],
        firstFrameMinusT90=frame - target,
        missing=a is None or b is None,
        startDisagrees=a is not None and b is not None and a != b,
    )
    if output["missing"] or output["startDisagrees"]:
        return output
    # Los tiempos pertenecen al final de cada ventana, nunca al centro.
    finish = a + CENTERS + 0.125
    before = finish <= frame + 1e-8
    gap = np.abs(x - y)
    changed = np.any(gap > 0, axis=(1, 2))
    visible = np.flatnonzero(changed & ~before)
    after = a + CENTERS - 0.125 >= target
    assert after.any()
    return dict(
        **output,
        prefixDifferent=bool(np.any(before & changed)),
        firstWindowMinusT90=float(finish[visible[0]] - target) if visible.size else np.inf,
        meanAbsRGBPostT90=float(gap[after].mean()),
    )


def quantiles(x):
    finite = np.array([a for a in x if np.isfinite(a)])
    return dict(
        n=int(finite.size),
        p05_p50_p95=np.quantile(finite, [0.05, 0.50, 0.95]).tolist()
        if finite.size else [],
    )


def delays(x):
    return dict(
        **quantiles(x),
        identicalOrAfterT90=sum(int(a > 0) for a in x),
        identicalOrAfterT90Plus500ms=sum(int(a > 0.5) for a in x),
        neverDifferent=sum(int(np.isinf(a)) for a in x),
    )


def summarize(pairs):
    aligned = [p for p in pairs if "prefixDifferent" in p]
    return dict(
        pairs=len(pairs),
        frameSeconds=delays([p["firstFrameMinusT90"] for p in pairs]),
        missingProfile=sum(p["missing"] for p in pairs),
        differentOrigins=sum(p["startDisagrees"] for p in pairs),
        aligned=len(aligned),
        prefixDifferent=sum(p["prefixDifferent"] for p in aligned),
        windowSeconds=delays([p["firstWindowMinusT90"] for p in aligned]),
        meanAbsRGBPostT90=quantiles([p["meanAbsRGBPostT90"] for p in aligned]),
    )


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    opts = parser.parse_args()
    while opts.wait and not (BANK / "ready.json").is_file():
        time.sleep(5)
    rows = json.loads((BANK / "reto.json").read_text())
    reports = json.loads((BANK / "intervencion.json").read_text())["details"]
    assert len(rows) == 768 and len(reports) == 96
    data = {}
    combined = []
    for i, arm in enumerate(ARM):
        assert all(r["arm90"] == arm for r in rows[2*i::8])
        pairs = [
            paired(p, q, report)
            for p, q, report in zip(rows[2*i::8], rows[2*i+1::8], reports, strict=True)
        ]
        data[arm] = summarize(pairs)
        combined.extend(pairs)
    data["total"] = summarize(combined)
    # Las cuatro intervenciones de una mano pueden fallar juntas.
    for key in ("firstFrameMinusT90", "firstWindowMinusT90"):
        eligible = [p for p in combined if key in p]
        data["total"][key + "ByHand"] = dict(
            anyEligible=len({p["seed"] for p in eligible}),
            anyAfterT90=len({p["seed"] for p in eligible if p[key] > 0}),
            anyAfterT90Plus500ms=len({p["seed"] for p in eligible if p[key] > 0.5}),
        )
    (HERE / "Distincion.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["total"])


if __name__ == "__main__":
    main()
