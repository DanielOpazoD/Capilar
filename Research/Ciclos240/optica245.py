"""Comparación secundaria del verde bajo cinco referencias con la misma regla de admisión."""

import numpy as np
import sys, json
from metricas245 import ROOT, read, report
from comparar245 import sets


def extract():
    from rutas240 import T
    from verde240 import optical, crossing, INNER

    result = {}
    for k in ["E173", "Ederiva", "Eestres"]:
        raw = np.load(T / "reticula" / (k + ".npy"), mmap_mode="r")
        data = read(T / "entradas" / (k + ".json"))
        a = np.load(T / "entradas" / (k + ".npz"))
        views = []
        flags = []
        for i in range(0, len(raw), 64):
            s = slice(i, i + 64)
            f = optical(raw[s], a["base"][s], True)
            y = f["views"][:, :, :5]
            q = (
                (f["quality"][:, :, INNER].mean((1, 2)) > 0.03)
                & (f["ref_quality"].mean((1, 2)) > 0.025)
                & a["v_available"][s]
                & a["geom"][s]
            )
            clocks = []
            for w in [y, y - y[:, -4:].mean(1, keepdims=True)]:
                v, ok = crossing(w, 0.1)
                clocks.append(v)
                assert np.all((v < 10) == ok)
            views.extend(np.stack(clocks, 1))
            flags.extend(q)
        for r in data:
            j = r["index"]
            if j is not None:
                result[r["key"]] = [
                    bool(flags[j]),
                    np.round(views[j], 10).tolist(),
                    float(a["start"][j]),
                ]
    return result


def audit(rows, z):
    assert len(z) == 1902
    for r in rows:
        ok, clocks, start = z.get(r["key"], (False, [[10] * 5] * 2, 0))
        for label, ts in zip(["reposo", "extremo"], clocks):
            times = sorted(t for t in ts if t < 10)

            def event(t):
                return (
                    dict(onset=start, at=start + 9.9, t90=t) if ok and t < 10 else None
                )

            r[label] = event(times[(len(times) - 1) // 2]) if len(times) >= 3 else None
            for l, t in zip(["directo", "halo", "cerca", "media", "lejos"], ts):
                r[label + l] = event(t)
        for k, baseline in (("reposo", "verde"), ("extremocerca", "cola")):
            assert bool(r[k]) == bool(r[baseline])
            if r[k]:
                assert abs(r[k]["t90"] - r[baseline]["t90"]) < 1e-6
    out = {}
    for label in ["reposo", "extremo"]:
        for l in ["", "directo", "halo", "cerca", "media", "lejos"]:
            q = report(rows, label + l)
            q.pop("false")
            out[label + l] = q
    return out


if __name__ == "__main__":
    path = ROOT / "Verde245.json"
    if "--extraer" in sys.argv:
        d = extract()
        with path.open("x") as f:
            json.dump(d, f, separators=(",", ":"))
            f.write("\n")
    a = audit(sets()[0], read(path))
    file = ROOT / "Optica245.json"
    if not file.exists():
        file.write_text(
            json.dumps(a, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(file) == a
    for k, w in a.items():
        print(k, w["valid"], w["hit"], w["fp"])
