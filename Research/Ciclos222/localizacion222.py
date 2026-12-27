"""Calcular métricas por mano y dirección. Solo NumPy."""

import json
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def report(rows, rule):
    accepted = [r for r in rows if r["normal"][rule]]
    errors = np.array([abs(r["normal"]["t"] - r["target"]) for r in accepted])
    result = dict(
        n=len(rows),
        accepted=len(accepted),
        mae=float(errors.mean()) if len(errors) else None,
        late=int((errors >= 0.15).sum()),
        reverse=sum(r["reverse"][rule] for r in rows),
        camera=sum(r["camera"][rule] for r in rows),
    )
    for field in ["post", "focused", "prior"]:
        d = []
        for r in accepted:
            point = r["normal"].get(field)
            if isinstance(point, dict):
                point = point["xy"]
            if point is not None:
                d.append(np.linalg.norm(np.subtract(r["center"], point)))
        result[field] = dict(
            n=len(d),
            median=float(np.median(d)) if d else None,
            far=int((np.array(d) > 6).sum()),
        )
    result["joint"] = (
        len(accepted)
        - result["focused"]["far"]
        - (len(accepted) - result["focused"]["n"])
    )
    return result


def run(filename, n):
    rows = json.loads((ROOT / filename).read_text())
    assert len(rows) == len({r["seed"] for r in rows}) == n
    groups = dict(
        total=rows,
        glove=[r for r in rows if r["glove"]],
        bare=[r for r in rows if not r["glove"]],
        multi=[r for r in rows if r["fingers"] > 1],
        single=[r for r in rows if r["fingers"] == 1],
    )
    return {
        k: {
            name: report(g, rule)
            for name, rule in [("220", "old"), ("222", "accepted")]
        }
        for k, g in groups.items()
    }


if __name__ == "__main__":
    results = dict(dev=run("Desarrollo222.json", 64), test=run("Retirada.json", 240))
    out = ROOT / "Localizacion.json"
    if not out.exists():
        out.write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")
    assert results == json.loads(out.read_text())
    for k, v in results["test"].items():
        print(
            k,
            [
                (w["n"], w["accepted"], w["joint"], w["reverse"], w["camera"])
                for w in v.values()
            ],
        )
