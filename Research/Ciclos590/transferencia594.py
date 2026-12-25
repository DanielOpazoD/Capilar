"""Pruebas suplementarias de captura directa, incluido un banco de mezclas adversarias."""

import json
import sys

import numpy as np
from observacion576 import features

from banco590 import HERE, WORK
from decision593 import RULE, candidate, decisions
from evaluar594 import summary
from luz594 import led, stationary
from nativo594 import read, samples
from optica590 import observe


def records(name):
    root = WORK / name
    if name == "mixtas":
        plan = json.loads((root / "camara594/pruebas.json").read_text())
        for r in plan:
            key = r["file"]
            doc = json.loads((root / "camara594" / key).read_bytes())
            z, q, pos, _ = read(doc, r["releaseUS"])
            yield (
                (
                    key,
                    r["profile"],
                    r["kind"],
                    r["d"] if r["kind"] == "llega" else None,
                    z,
                    q,
                    pos,
                ),
                doc["auxiliary570"].get("ambientRatio"),
            )
    else:
        for row in samples(root):
            doc = json.loads((root / "camara594" / row[0]).read_bytes())
            yield row, doc["auxiliary570"].get("ambientRatio")


def screen(name):
    x = []
    full = []
    rows = []
    checks = []
    for (key, g, k, d, z, q, pos), ratio in records(name):
        ok = bool(np.isfinite(z).all() and np.isfinite(q).all())
        rows.append(
            {
                "id": key,
                "grupo": g,
                "caso": k,
                "verdad": d,
                "valida": ok,
                "led": ratio is not None,
            }
        )
        checks.append(stationary(z, pos, ratio))
        x.append(observe(z, q, pos) if ok else np.zeros((101, 24), "f"))
        full.append(features(z, q, pos) if ok else np.full((101, 60), np.nan, "f"))
    x = np.stack(x)
    if name == "cuadros":
        from decision593 import reference

        b = reference(name)
        p = np.load(WORK / "cuadros_redes.npy")
    else:
        import inferir577
        import torch

        from comparar590 import baseline
        from inferir591 import DEVICE, ensembles

        if DEVICE == "mps":
            from verificar582 import predict

            inferir577.predict = predict
            torch.set_num_threads(1)
        f = np.stack(full)
        b, _ = baseline(f[:, :81], f)
        p = ensembles(x)
    c = candidate(x, p)
    a = decisions(c, b, json.loads(RULE.read_text())["corte"])["union"]
    times = np.array(
        [led({k: v[i] for k, v in c.items()}, s) for i, s in enumerate(checks)]
    )
    u = np.where(np.isfinite(a), a, times)
    for i, r in enumerate(rows):
        r.update(aceptaLED=checks[i] is not None)
        for title, t in (("base", b), ("union", a), ("continua", u)):
            r[title] = float(t[i]) if np.isfinite(t[i]) else None
    return {
        "base": summary(rows, b, b),
        "union": summary(rows, a, b),
        "continua": summary(rows, u, b),
        "filas": rows,
    }


if __name__ == "__main__":
    for name in sys.argv[1:]:
        result = screen(name)
        print(name, "controles", result["continua"]["controles"], flush=True)
        for k in ("base", "union", "continua"):
            v = result[k]
            print(k, v["llegadas"], v["clases"], "anticipa", v["anticipa"], flush=True)
        (HERE / f"Luz594-{name}.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n"
        )
