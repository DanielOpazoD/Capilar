"""Extraer para el panel las dos curvas latentes del error común del examen."""

import numpy as np
import json
from metricas257 import ROOT, read

if __name__ == "__main__":
    rows = read(ROOT / "lecturas/Y173.json")
    false = read(ROOT / "Resultado.json")["sets"]["total"]["256"]["false"]
    (control,) = [r for r in rows if r["key"] in false]
    assert all(control[k] for k in ["244", "250", "256"])
    events = [
        r
        for r in rows
        if r["seed"] == control["seed"]
        and r["slot"] in (control["slot"] - 1, control["slot"])
    ]
    assert len(events) == 2 and events[0]["T"] is not None
    with np.load(ROOT.parents[1] / "build/ciclos252/banco/173/referencia.npz") as f:
        ref = dict(zip(f["keys"], f["d"]))
    out = [
        dict(
            key=r["key"],
            candidate=r["256"],
            T=r["T"],
            why=r["via"],
            recovery=(1 - ref[r["key"]]).tolist(),
        )
        for r in events
    ]
    (ROOT / "Ejemplo257.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    )
