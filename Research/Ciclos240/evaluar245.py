"""Puntuar el modelo cerrado, añadiendo la referencia solo tras obtener las predicciones."""

import numpy as np
from rutas240 import T, ROOT, read, write
from lector244 import batch
from preparar245 import OLD, NEW
from sello244 import verify


def run(k):
    verify()
    folder = T / "entradas"
    out = ROOT / "lecturas" / f"{k}.json"
    if out.exists():
        raise FileExistsError(out)
    with np.load(folder / (k + ".npz")) as z:
        a = {n: z[n] for n in z if n[:2] not in ("v_", "p_")}
        v = {n[2:]: z[n] for n in z if n.startswith("v_")}
        p = {n[2:]: z[n] for n in z if n.startswith("p_")}
    pred = batch(a, v, p)
    rows = read(folder / (k + ".json"))
    for r in rows:
        i = r.pop("index")
        r.pop("226", None)
        if i is None:
            r.update(
                dict.fromkeys(["238", "acuerdo", "244", "verde", "cola", "sinAjuste"]),
                via="sin seguimiento",
            )
        else:
            assert bool(r["232"]) == a["admitted"][i] and bool(r["220"]) == a["c"][i]
            r.update(pred[i])
        if k not in NEW:
            for col in (
                "riesgos",
                "sensibilidad",
                "apoyos",
                "margen",
                "verde",
                "cola",
                "sinAjuste",
            ):
                r.pop(col, None)
    verify()
    out.parent.mkdir(exist_ok=True)
    write(out, rows)
    print(k, len(rows), flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        for name in OLD if k == "archivo" else NEW if k == "nuevo" else [k]:
            run(name)
