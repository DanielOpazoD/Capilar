"""Prueba contrafactual de celdas ausentes con reloj y clase por separado."""

from rutas514 import HERE
import json
import numpy as np
from evaluar514 import SIGNALS, ARCHIVE
from metricas490 import TAGS, auc
from lector514 import verify
import torch, inferir505, inferir512


def evaluate(rows, x):
    assert len(rows) == len(x)
    valid = np.array([bool(r["valid"]) for r in rows])
    x = x[valid]
    T = np.array([r["T"] or 0 for r in rows])[valid]
    band = (T >= 7) & (T <= 8.5)
    out = {}
    for name, run in [("505", inferir505.predict), ("512", inferir512.predict)]:
        out[name] = {}
        for scenario, start, cells in [
            ("intacto", 13, []),
            ("fila", 13, list(range(5))),
            ("columna", 13, list(range(2, 25, 5))),
            ("posterior", 16, list(range(2, 25, 5))),
        ]:
            copy = x.copy()
            for idx in cells:
                copy[:, start:, 248 + idx * 4 : 252 + idx * 4] = 0
            preds = run(copy)
            vals = {
                key: np.array([p[key] for p in preds])
                for key in ("event", "late", "point")
            }
            if scenario == "intacto":
                base = vals
            d = {k: np.abs(vals[k] - base[k]) for k in vals}
            if name == "512" and scenario == "posterior":
                assert d["late"].max() < 1e-5 and d["point"].max() < 1e-5
            out[name][scenario] = dict(
                n=len(x),
                mean={k: float(v.mean()) for k, v in d.items()},
                p90={k: float(np.quantile(v, 0.9)) for k, v in d.items()},
                event=auc(T > 0, vals["event"]),
                late=auc(T[band] >= 8, vals["late"][band]),
            )
    return out


if __name__ == "__main__":
    verify(True)
    torch.set_num_threads(1)
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    assert [r["tag"] for r in rows] == [t for t in TAGS for _ in range(144)]
    with np.load(SIGNALS, allow_pickle=False) as z:
        result = evaluate(rows, np.concatenate([z[k] for k in TAGS]))
    (HERE / "Sensibilidad514.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
