"""Replay sellado, con ensayos de sensibilidad y trazabilidad por archivo."""

import json
import numpy as np
from rutas538 import HERE, WORK
from diagnostico538 import pack
from decision538 import decide
from lector538 import limits
from metricas538 import report, counts
from optica538 import WINDOWS, endpoint


def save(name, v):
    (HERE / name).write_text(
        json.dumps(v, ensure_ascii=False, allow_nan=False, indent=2, default=float)
        + "\n"
    )


def assemble():
    from datos536 import read_groups, GROUPS

    gs = ["test", "t2", "t3"]
    x, m = read_groups(gs)
    fixed = np.concatenate(
        [np.load(WORK / f"fija/{s}.npz")["x"] for g in gs for s in GROUPS[g]]
    )
    prev = json.loads((WORK / "anterior.json").read_text())
    assert len(m) == len(prev) == 648 and [r["key"] for r in m] == [
        r["key"] for r in prev
    ]
    np.savez_compressed(
        HERE / "Examen538.npz",
        x=x,
        fixed=fixed,
        meta=json.dumps(m),
        previous=json.dumps(prev),
    )


def audit(x, meta):
    a = pack(x, meta)
    return [[decide(v, limits()) for v in row] for row in a]


def run():
    from sellar538 import verify

    verify()
    with np.load(HERE / "Examen538.npz") as f:
        x, meta, fixed, prior = (
            f["x"],
            json.loads(str(f["meta"])),
            f["fixed"],
            json.loads(str(f["previous"])),
        )
    full = audit(x, meta)
    summary = {}
    for k, out in zip(WINDOWS, full):
        d = report(meta, k, out, prior if k == "corto" else None)
        valid = [r for r in meta if r["T"] and r["T"] <= endpoint(r, k)]
        d["onset100"] = sum(abs(m["onset"] - m["pre"]) <= 0.100001 for m in meta)
        d["rejects"] = {
            why: sum(
                m["T"] is not None
                and m["T"] <= endpoint(m, k)
                and o["538"] is None
                and o["reason"] == why
                for o, m in zip(out, meta)
            )
            for why in ["corta", "señal", "estabilidad", "cierre"]
        }
        assert sum(d["rejects"].values()) + d["538"]["reported"] == len(valid)
        summary[str(k)] = d
        print(k, d["538"], flush=True)
    save(
        "Decisiones538.json",
        [
            dict(
                **r,
                previous=p["t"],
                reads={str(k): o[i] for k, o in zip(WINDOWS, full)},
            )
            for i, (r, p) in enumerate(zip(meta, prior))
        ],
    )
    # Mantener el mismo reloj y la misma calidad registrada, reemplazando las lecturas entre cuadros por la última disponible.
    slow = x.copy()
    slow[:, :, :132] = x[:, (np.arange(x.shape[1]) // 3) * 3, :132]
    slow[:, :, 137:140] = x[:, (np.arange(x.shape[1]) // 3) * 3, 137:140]
    for name, ablation in [("fija", fixed), ("10Hz", slow)]:
        for k, out in zip(WINDOWS, audit(ablation, meta)):
            summary[str(k)][name] = counts(meta, k, [o["538"] for o in out])
    save("Resultados538.json", summary)


if __name__ == "__main__":
    import sys

    if "--pack" in sys.argv:
        assemble()
    run()
