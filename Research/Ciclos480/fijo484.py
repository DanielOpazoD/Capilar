"""Análisis posterior. Mantener exactamente la decisión 478R y ajustar solo su tiempo."""

import json
from metricas484 import stats, partition, bootstrap, mark
from datos483 import HERE
from politica484 import conservative


def fixed(r):
    p = r["478R"]
    if p is None or p["side"] == 1:
        return p
    v, _ = conservative(r)
    return dict(p, t=v["t"]) if v else p


def evaluate(rows):
    for r in rows:
        a, b = r["478R"], fixed(r)
        assert bool(a) == bool(b) and (
            not a or (a["side"], a["at"]) == (b["side"], b["at"])
        )
        r["fijo"] = b
        assert all(
            mark(r, a)[k] == mark(r, b)[k]
            for k in ("fp", "wrong", "point", "emitted", "correctLong")
        )
    groups = partition(rows)
    return {
        k: dict(
            tuned=stats(groups[k], "fijo", "478R"),
            prior=stats(groups[k], "478R", "478R"),
            intervals=bootstrap(groups[k], "fijo"),
        )
        for k in ["banda", "total", "fuera"]
    }


if __name__ == "__main__":
    a, b, c = [
        list(map(json.loads, (HERE / f"{key}484.jsonl").read_text().splitlines()))
        for key in ("Evaluacion", "Extra", "Repeticion")
    ]
    report = {
        k: evaluate(v)
        for k, v in [
            ("inicial", a),
            ("extra", b),
            ("repeticion", c),
            ("conjunto", b + c),
        ]
    }
    (HERE / "SoloTiempo484.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(report["conjunto"]["banda"])
