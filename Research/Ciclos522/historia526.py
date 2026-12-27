"""Solo bancos históricos posteriores al entrenamiento, sin evaluar el banco 526."""

import json
import numpy as np
from rutas526 import HERE, WORK
from intervenciones522 import regions
from visibilidad512 import assess
from zonas516 import predict


def history():
    out = []
    samples = []
    for k in (502, 508, 514, 520):
        f = HERE.parent / f"Ciclos{k - 4}"
        rows = list(
            map(json.loads, (f / f"Evaluacion{k}.jsonl").read_text().splitlines())
        )
        with np.load(f / f"Entradas{k}.npz", allow_pickle=False) as db:
            for tag in ("examen", "replica", "extra"):
                for r, x in zip(
                    [r for r in rows if r["tag"] == tag], db[tag], strict=True
                ):
                    r["visible"] = assess(x)
                    r["zones"] = predict(x)
                    r["patches"] = regions(x) if r["tracked"] and not r["496"] else []
                    samples.append(x)
                    out.append(r)
        print(k, len(out), flush=True)
    assert len(out) == 1872 and len(set(r["seed"] for r in out)) == 208
    np.save(WORK / "hist.npy", np.stack(samples))
    (WORK / "hist.json").write_text(json.dumps(out, allow_nan=False))


if __name__ == "__main__":
    history()
