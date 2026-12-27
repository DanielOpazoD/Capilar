"""Describir por qué se admite o rechaza el control antiguo. Solo lectura posterior."""

import torch, numpy as np
from rutas216 import ROOT, D, BUILD, read, write
from datos186 import transform
from lector220 import emit
from sello220 import verify

if __name__ == "__main__":
    torch.set_num_threads(1)
    verify()
    archive = read(ROOT / "R203.json")
    case = read(D / "Pareja203.json")
    refs = [next(r for r in archive if r["key"] == c["scene"]["key"]) for c in case]
    keys = [a["key"] for a in refs]
    with np.load(BUILD / "ciclos198/previo173.npz") as f:
        selected = [f["keys"].tolist().index(k) for k in keys]
        atlas = transform(f["atlas"][selected])
        a = {k: f[k][selected] for k in f.files if k not in ("keys", "atlas")}
    scores = emit(a, atlas, [True] * 2, [r["214"]["onset"] for r in refs])
    policy = read(ROOT / "Regla217.json")["rule"]
    report = []
    for item, r, s in zip(case, refs, scores, strict=True):
        assert bool(r["220"]) == bool(s["220"])
        if r["220"]:
            assert abs(r["220"]["t90"] - s["220"]["t90"]) < 0.001
        heads = np.array(s["forecast"])
        report.append(
            dict(
                scene=item["scene"],
                route=s["route220"],
                t214=r["214"],
                t220=r["220"],
                armCross=(1 - heads[:, 38]).tolist(),
                armNear=heads[:, 41].tolist(),
                crossLogit=s["confidence"][0],
                corroborate=policy["corroborate"],
                nearVeto=bool(s["confidence"][0] <= policy["corroborate"]),
            )
        )
    write(ROOT / "Pareja.json", report)
    print([(r["crossLogit"], r["armCross"]) for r in report])
