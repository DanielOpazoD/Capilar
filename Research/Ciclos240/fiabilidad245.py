"""Auditoría de probabilidades post hoc. No interviene en la regla ni en el sellado."""

from metricas245 import ROOT, read
import numpy as np
import json, sys


def truth(rows):
    from rutas240 import T

    result = {}
    for k in ("173", "deriva", "estres"):
        with np.load(T / "banco" / k / "referencia.npz") as a:
            for key, d in zip(a["keys"], a["d"]):
                result[str(key)] = [float(d[-1]), float(np.ptp(d[-5:]))]
    assert len(result) == len(rows) and result.keys() == {r["key"] for r in rows}
    return result


def audit(rows, ref):
    def calc(q, y):
        return dict(
            n=len(q),
            mean=float(q.mean()),
            observed=float(y.mean()),
            brier=float(np.mean((q - y) ** 2)),
        )

    def group(a):
        p = np.array([r["riesgos"] for r in a])
        yes = np.array([r["T"] is not None for r in a])
        end = np.array([ref[r["key"]] for r in a])
        stable = yes & (np.abs(end[:, 0]) <= 0.05) & (end[:, 1] <= 0.02)
        assert (p[:, [0, 2]] >= 0).all() and (p[:, [0, 2]] <= 1).all()
        return dict(
            cross=calc(p[:, 0], yes),
            terminal=calc(p[:, 2], stable),
            simultaneous=int((p[:, 2] > p[:, 0] + 1e-6).sum()),
            above=int(((p[:, 2] >= 0.9) & ~stable).sum()),
            maxExcess=float((p[:, 2] - p[:, 0]).max()),
            bins=[
                calc(p[ix, 2], stable[ix])
                for ix in (
                    (lo <= p[:, 2]) & (p[:, 2] < hi)
                    for lo, hi in zip(
                        [0, 0.1, 0.5, 0.9, 0.99], [0.1, 0.5, 0.9, 0.99, 1.01]
                    )
                )
                if ix.any()
            ],
        )

    tracked = [r for r in rows if "riesgos" in r]
    pair = [r for r in rows if r["seed"] == 15300012 and r["slot"] in (0, 1)]
    assert len(pair) == 2 and (pair[0]["T"] is None) != (pair[1]["T"] is None)
    assert all(
        pair[0].get(k) == pair[1].get(k)
        for k in ["244", "riesgos", "via", "apoyos", "margen"]
    )
    return dict(
        tracked=group(tracked),
        published=group([r for r in tracked if r["244"]]),
        slow=group([r for r in tracked if r["bank"] == "estres"]),
        same=[
            {k: r.get(k) for k in ("key", "T", "244", "via", "riesgos")} for r in pair
        ],
    )


if __name__ == "__main__":
    rows = sum(
        [
            read(ROOT / "lecturas" / ("E" + k + ".json"))
            for k in ("173", "deriva", "estres")
        ],
        [],
    )
    path = ROOT / "Terminal245.json"
    if "--extraer" in sys.argv:
        with path.open("x") as u:
            json.dump(truth(rows), u, indent=1)
            u.write("\n")
    output = ROOT / "Fiabilidad245.json"
    a = audit(rows, read(path))
    if not output.exists():
        output.write_text(
            json.dumps(a, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(output) == a
    print(a["same"], a["tracked"], a["published"]["terminal"])
