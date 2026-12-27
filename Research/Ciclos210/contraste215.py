"""Revisar después del examen la pareja histórica del 203 sin cambiar ninguna regla."""
import torch
import numpy as np
from rutas210 import V, ROOT, read, write
from evaluar215 import one
from sello214 import verify


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    known = read(ROOT / "Historico203.json")
    false = next(r for r in known if r["key"] == "bb054159ae5dcd35e3000614")
    records = read(V / "banco/173/prueba" / f"{false['seed']}.json")
    pair = {r["slot"]: r for r in one("173", V) if r["seed"] == false["seed"]}
    result = []
    for i in (0, 1):
        a, r = records[i], pair[i]
        assert a["key"] == r["key"]
        prior = next(q for q in known if q["key"] == a["key"])
        assert prior["214"] == r["214"]
        result.append(dict(
            scene={k: a[k] for k in ("key", "T", "ceiling", "mode", "condition", "fps", "crf", "fingers", "glove", "law")},
            decision={k: r[k] for k in ("202", "208", "214")},
            score=r["score214"], pCross=float(1 / (1 + np.exp(-r["score214"][0]))),
            clocks=r["dates"], weights=r["weights"],
        ))
    print(result)
    write(ROOT / "Pareja203.json", result)
